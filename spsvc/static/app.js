// Pequenos comportamentos da tela. Sem bibliotecas: JavaScript puro.
document.addEventListener("DOMContentLoaded", () => {
  // 1) Clicar na linha da tabela abre o registro
  document.querySelectorAll("tr[data-href]").forEach(tr =>
    tr.addEventListener("click", e => { if (!e.target.closest("a,button")) location.href = tr.dataset.href; }));

  // 2) Pedir confirmação antes de ações importantes
  document.querySelectorAll("form[data-confirmar]").forEach(f =>
    f.addEventListener("submit", e => { if (!confirm(f.dataset.confirmar)) e.preventDefault(); }));

  // 3) Campo que só aparece dependendo de outro (ex.: "Foto da DRA" só se "Se recusou")
  const valorDe = (form, nome) => {
    const marcados = [...form.querySelectorAll(`[name="${nome}"]`)].filter(el =>
      (el.type === "radio" || el.type === "checkbox") ? el.checked : true);
    return marcados.map(el => el.value);
  };
  document.querySelectorAll("[data-formulario]").forEach(form => {
    const condicionais = form.querySelectorAll("[data-se-campo]");
    const atualizar = () => condicionais.forEach(div => {
      const valores = JSON.parse(div.dataset.seValores);
      const mostra = valorDe(form, div.dataset.seCampo).some(v => valores.includes(v));
      div.hidden = !mostra;
      div.querySelectorAll("input,select,textarea").forEach(el => el.disabled = !mostra);
    });
    form.addEventListener("change", atualizar);
    atualizar();

    // 4) Listas que dependem do terminal (WC, vaga, comércio...) só mostram itens do terminal escolhido
    const term = form.querySelector("[data-terminal-campo]");
    const filtrarPorTerminal = () => {
      if (!term) return;
      form.querySelectorAll("option[data-terminal]").forEach(op => {
        const ok = !term.value || op.dataset.terminal === term.value;
        op.hidden = !ok; op.disabled = !ok;
        if (!ok && op.selected) op.parentElement.value = "";
      });
    };
    if (term) { term.addEventListener("change", filtrarPorTerminal); filtrarPorTerminal(); }
  });

  // 5) Filtro de texto em listas de marcar (ex.: equipe)
  document.querySelectorAll("[data-filtra]").forEach(inp => inp.addEventListener("input", () => {
    const termo = inp.value.toLowerCase();
    document.querySelectorAll(inp.dataset.filtra + " label").forEach(l =>
      l.hidden = termo && !l.textContent.toLowerCase().includes(termo) && !l.querySelector("input").checked);
  }));

  // 6) Assinatura desenhada com o dedo ou o mouse
  document.querySelectorAll("[data-assinatura]").forEach(caixa => {
    const canvas = caixa.querySelector("canvas"), campo = caixa.querySelector("input"), ctx = canvas.getContext("2d");
    let desenhando = false, usou = false;
    ctx.lineWidth = 2.5; ctx.lineCap = "round";
    const ponto = e => { const r = canvas.getBoundingClientRect();
      return [(e.clientX - r.left) * canvas.width / r.width, (e.clientY - r.top) * canvas.height / r.height]; };
    canvas.addEventListener("pointerdown", e => { desenhando = true; usou = true; ctx.beginPath(); ctx.moveTo(...ponto(e)); });
    canvas.addEventListener("pointermove", e => { if (desenhando) { ctx.lineTo(...ponto(e)); ctx.stroke(); } });
    const fim = () => { if (desenhando) { desenhando = false; campo.value = canvas.toDataURL("image/png"); } };
    canvas.addEventListener("pointerup", fim); canvas.addEventListener("pointerleave", fim);
    caixa.querySelector("[data-limpar]").addEventListener("click", () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height); campo.value = ""; usou = false; });
  });

  // 7) Pegar localização (GPS) do celular
  document.querySelectorAll("[data-gps]").forEach(b => b.addEventListener("click", () => {
    const alvo = document.querySelector(b.dataset.gps);
    if (!navigator.geolocation) return alert("Este aparelho não informa localização.");
    b.textContent = "Buscando...";
    navigator.geolocation.getCurrentPosition(
      p => { alvo.value = p.coords.latitude.toFixed(6) + "," + p.coords.longitude.toFixed(6); b.textContent = "📍 Atualizar"; },
      () => { alert("Não foi possível pegar a localização (permita o acesso)."); b.textContent = "📍 Pegar localização"; },
      { enableHighAccuracy: true, timeout: 15000 });
  }));

  // 8) Checklist: "Não aplica" esconde as perguntas da seção
  document.querySelectorAll("[data-secao]").forEach(sec => sec.addEventListener("change", e => {
    if (e.target.matches("[data-situacao]")) sec.querySelector(".perguntas").hidden = e.target.value === "Não aplica";
  }));

  // 9) Evitar envio duplo (dois cliques em Salvar)
  document.querySelectorAll("form").forEach(f => f.addEventListener("submit", e => {
    if (!e.defaultPrevented) setTimeout(() => f.querySelectorAll("button").forEach(b => b.disabled = true), 0);
  }));
});
