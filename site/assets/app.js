// Lê dados/radar.json e monta a página. Código próprio, sem bibliotecas.
(function () {
  "use strict";

  function el(tag, texto, classe) {
    var e = document.createElement(tag);
    if (texto !== undefined) e.textContent = texto; // textContent evita injeção de HTML
    if (classe) e.className = classe;
    return e;
  }
  function fmtData(iso) {
    var p = String(iso).split("-");
    return p.length === 3 ? p[2] + "/" + p[1] + "/" + p[0] : iso;
  }
  function semAcento(s) {
    return String(s).normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
  }

  var dados, nomes = {};

  function contadores() {
    var box = document.getElementById("contadores");
    var r = dados.resumo;
    [[r.materias, "matérias de vereadores e do Executivo na listagem oficial"],
     [r.sessoes != null ? r.sessoes : "—", "sessões plenárias com ata publicada"],
     [r.atas_com_presenca != null ? r.atas_com_presenca : "—", "atas com lista de presença lida"],
     [r.votacoes_nominais != null ? r.votacoes_nominais : "—", "votações com voto de cada vereador registrado"]]
      .forEach(function (c) {
        var d = el("div", undefined, "contador");
        d.appendChild(el("strong", c[0]));
        d.appendChild(el("span", c[1]));
        box.appendChild(d);
      });
  }

  function pctPresenca(v) {
    var t = v.sessoes_total || dados.total_sessoes;
    return t && v.sessoes_presentes != null ? Math.round(v.sessoes_presentes / t * 100) + "%" : null;
  }

  var FOTOS = {"denise-marques": "png", "eninho": "jpg", "fabinho": "png", "filipe-branco": "jpg", "flavio-maciel": "png", "gaucho-dos-bairros": "jpg", "giovani-moralles": "jpg", "glauber": "jpg", "julio-lamim": "png", "juquinha": "png", "lary": "jpg", "laurinha": "jpg", "luka": "jpg", "nando-ribeiro": "png", "nilton-machado": "png", "regininha": "png", "repolhinho": "jpg", "rogerio-gomes": "png", "rovam-castro": "jpg", "salomao-moraes": "png", "spotorno": "jpg"};

  function grade() {
    var g = document.getElementById("grade-vereadores");
    dados.vereadores.slice()
      .sort(function (a, b) { return a.nome.localeCompare(b.nome, "pt-BR"); })
      .forEach(function (v) {
        var b = el("button", undefined, "vereador");
        b.type = "button";
        var ini = v.nome.replace(/\(.*\)/, "").split(/\s+/).filter(function (p) { return p.length > 2 && p[0] === p[0].toUpperCase(); });
        var letras = ((ini[0] || v.nome)[0] + (ini.length > 1 ? ini[ini.length - 1][0] : "")).toUpperCase();
        var av = el("span", letras, "avatar");
        var ext = FOTOS[v.id];
        if (ext) {
          var im = new Image();
          im.alt = "Foto de " + v.nome;
          im.onload = function () { av.textContent = ""; av.classList.add("com-foto"); av.appendChild(im); };
          im.src = "fotos/" + v.id + "." + ext;
        }
        b.appendChild(av);
        var info = el("span", undefined, "info");
        info.appendChild(el("span", v.nome, "nome"));
        info.appendChild(el("span", v.partido, "partido"));
        info.appendChild(el("span", v.propostas + " propostas · " + (pctPresenca(v) ? pctPresenca(v) + " de presença" : "presença não coletada"), "linha"));
        b.appendChild(info);
        b.addEventListener("click", function () { abrirFicha(v); });
        g.appendChild(b);
      });
  }

  function abrirFicha(v) {
    var c = document.getElementById("ficha-conteudo");
    c.textContent = "";
    c.appendChild(el("h3", v.nome));
    c.appendChild(el("p", v.partido + " · legislatura " + dados.legislatura, "pequeno"));
    var t = el("table"), tb = el("tbody");
    [["Propostas apresentadas", v.propostas],
     ["Presença nas sessões", pctPresenca(v) ? pctPresenca(v) + " (" + v.sessoes_presentes + " de " + (v.sessoes_total || dados.total_sessoes) + ")" : "ainda não coletada"],
     ["Votos sim", v.votos ? v.votos.sim : "ainda não coletado"], ["Votos não", v.votos ? v.votos.nao : "ainda não coletado"],
     ["Abstenções", v.votos ? v.votos.abstencao : "ainda não coletado"], ["Ausente na votação", v.votos ? v.votos.ausente : "ainda não coletado"]]
      .forEach(function (l) {
        var tr = el("tr"); tr.appendChild(el("td", l[0])); tr.appendChild(el("td", l[1])); tb.appendChild(tr);
      });
    t.appendChild(tb); c.appendChild(t);
    c.appendChild(el("h4", "Propostas recentes"));
    var ul = el("ul"), achou = false;
    dados.proposicoes.forEach(function (p) {
      if (p.autores.indexOf(v.id) !== -1) {
        achou = true;
        var li = el("li", p.tipo + " nº " + p.numero + "/" + p.ano + " — " + p.ementa + " ");
        var a = el("a", "documento"); a.href = p.fonte_url; li.appendChild(a); ul.appendChild(li);
      }
    });
    if (!achou) ul.appendChild(el("li", "Nenhuma na lista exibida."));
    c.appendChild(ul);
    var d = document.getElementById("ficha");
    if (d.showModal) d.showModal(); else d.setAttribute("open", "");
  }

  function proposicoes(filtro) {
    var ul = document.getElementById("lista-proposicoes");
    ul.textContent = "";
    var f = semAcento(filtro || "").trim();
    var lista = dados.proposicoes.filter(function (p) {
      if (!f) return true;
      var autores = p.autores.map(function (id) { return nomes[id] || id; }).join(" ");
      return semAcento(p.tipo + " " + p.ementa + " " + autores).indexOf(f) !== -1;
    });
    document.getElementById("busca-contagem").textContent =
      f ? lista.length + " resultado(s) para “" + filtro.trim() + "”" : "";
    lista.forEach(function (p) {
      var li = el("li");
      li.appendChild(el("div", p.tipo + " nº " + p.numero + "/" + p.ano, "titulo"));
      li.appendChild(el("div", p.ementa));
      var autores = p.autores.map(function (id) { return nomes[id] || id; }).join(", ");
      var meta = el("div", "Autor(es): " + autores + " · " + fmtData(p.data) + " · " + p.situacao + " · ", "meta");
      var a = el("a", "ver documento de origem"); a.href = p.fonte_url;
      meta.appendChild(a); li.appendChild(meta); ul.appendChild(li);
    });
  }

  function linkSessao(x) {
    var p = el("p", undefined, "pequeno");
    var a = el("a", "Ver esta sessão no portal oficial da Câmara");
    a.href = x.link; a.target = "_blank"; a.rel = "noopener";
    p.appendChild(a);
    return p;
  }

  function sessoesEVotacoes() {
    var ss = (dados.sessoes || []).slice().reverse();
    var boxS = document.getElementById("lista-sessoes"), boxV = document.getElementById("lista-votacoes");
    if (!boxS || !ss.length) return;
    ss.forEach(function (x) {
      var d = el("details", undefined, "sessao");
      var r = el("summary");
      r.appendChild(el("strong", fmtData(x.data)));
      r.appendChild(document.createTextNode(" · sessão nº " + x.sessao + " · " + x.presentes + " presentes"));
      d.appendChild(r);
      d.appendChild(el("p", x.ausentes.length ? "Ausentes: " + x.ausentes.join(", ") + "." : "Todos os vereadores em exercício estiveram presentes.", "pequeno"));
      d.appendChild(linkSessao(x));
      boxS.appendChild(d);
      if (!x.divergentes.length) return;
      var v = el("details", undefined, "sessao");
      var rv = el("summary");
      rv.appendChild(el("strong", fmtData(x.data)));
      rv.appendChild(document.createTextNode(" · sessão nº " + x.sessao + " · " + x.votacoes + " votações nominais, " + x.divergentes.reduce(function (a, b) { return a + b.vezes; }, 0) + " com voto contrário ou abstenção"));
      v.appendChild(rv);
      v.appendChild(linkSessao(x));
      var grupos = {};
      x.divergentes.forEach(function (g) {
        var k = g.nao.join("|") + "#" + g.abstencao.join("|");
        if (!grupos[k]) grupos[k] = { g: g, n: 0, m: [] };
        grupos[k].n += g.vezes;
        grupos[k].m = grupos[k].m.concat(g.materias || []);
      });
      var ul = el("ul");
      Object.keys(grupos).forEach(function (k) {
        var g = grupos[k].g, t = (grupos[k].n === 1 ? "1 votação" : grupos[k].n + " votações") + ": ";
        if (g.nao.length) t += "votaram contra: " + g.nao.join(", ") + ". ";
        if (g.abstencao.length) t += "abstiveram-se: " + g.abstencao.join(", ") + ". ";
        var li = el("li", t);
        var cont = {}, ordem = [];
        grupos[k].m.forEach(function (m) {
          var kk = m.titulo + " (" + m.autor + ") — " + m.resultado.toLowerCase();
          if (!cont[kk]) { cont[kk] = 0; ordem.push(kk); }
          cont[kk]++;
        });
        if (ordem.length) {
          var sub = el("ul", undefined, "materias");
          ordem.forEach(function (kk) { sub.appendChild(el("li", (cont[kk] > 1 ? cont[kk] + "× " : "") + kk)); });
          li.appendChild(sub);
        }
        ul.appendChild(li);
      });
      v.appendChild(ul);
      boxV.appendChild(v);
    });
  }

  var votTodas = null, votFiltro = [], votMostra = 0;
  function votacoesTodas() {
    var box = document.getElementById("lista-todas-votacoes");
    if (!box) return;
    fetch("dados/votacoes.json").then(function (r) { return r.json(); }).then(function (d) {
      votTodas = d;
      d.votacoes.reverse();
      aplicaVot("");
      document.getElementById("busca-votacoes").addEventListener("input", function (e) { aplicaVot(e.target.value); });
      document.getElementById("mais-votacoes").addEventListener("click", function () { desenhaVot(); });
    }).catch(function () { document.getElementById("votacoes-contagem").textContent = "Não foi possível carregar as votações."; });
  }
  function aplicaVot(q) {
    var t = semAcento(q).trim();
    votFiltro = votTodas.votacoes.filter(function (v) {
      if (!t) return true;
      var txt = semAcento((v.t || "") + " " + (v.p || "") + " " + (v.u2 || "") + " " + fmtData(v.d) + " sessao " + v.s + " " + v.r + " " + (v.nao || []).join(" "));
      return t.split(/\s+/).every(function (w) { return txt.indexOf(w) > -1; });
    });
    document.getElementById("lista-todas-votacoes").textContent = "";
    votMostra = 0;
    document.getElementById("votacoes-contagem").textContent = votFiltro.length + " votações encontradas" + (t ? "" : " (as mais recentes primeiro)") + ".";
    desenhaVot();
  }
  function desenhaVot() {
    var box = document.getElementById("lista-todas-votacoes");
    votFiltro.slice(votMostra, votMostra + 50).forEach(function (v) {
      var li = el("li");
      li.appendChild(el("div", v.t || "Votação sem título coletado (veja a sessão no portal)", "titulo"));
      if (v.p) li.appendChild(el("div", v.p.length > 200 ? v.p.slice(0, 200) + "…" : v.p, "meta"));
      var m = el("div", undefined, "meta");
      m.appendChild(document.createTextNode(fmtData(v.d) + " · sessão " + v.s + (v.u2 ? " · autor: " + v.u2 : "") + " · " + v.r + " · " + v.f + " a favor, " + v.c + " contra, " + v.a + " abstenções, " + v.u + " sem voto registrado · "));
      var a = el("a", "ver no portal"); a.href = votTodas.links[v.s]; a.target = "_blank"; a.rel = "noopener";
      m.appendChild(a); li.appendChild(m);
      if (v.nao && v.nao.length) li.appendChild(el("div", "Contra: " + v.nao.join(", ") + (v.abst && v.abst.length ? ". Abstenção: " + v.abst.join(", ") : "") + ".", "meta"));
      box.appendChild(li);
    });
    votMostra += 50;
    document.getElementById("mais-votacoes").hidden = votMostra >= votFiltro.length;
  }

  fetch("dados/radar.json")
    .then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); })
    .then(function (d) {
      dados = d;
      d.vereadores.forEach(function (v) { nomes[v.id] = v.nome; });
      if (d.exemplo) document.getElementById("faixa-exemplo").hidden = false;
      document.getElementById("periodo").textContent = d.periodo;
      document.getElementById("legislatura").textContent = d.legislatura;
      document.getElementById("fonte").textContent = d.fonte + (d.periodo_votos ? " Presença e votos: sessões de " + d.periodo_votos + "; 'ausente na votação' significa que não houve voto registrado do vereador naquela votação. Proposições: ano de 2026." : "");
      document.getElementById("gerado-em").textContent = fmtData(d.gerado_em);
      contadores(); grade(); proposicoes(""); sessoesEVotacoes(); votacoesTodas();
      document.getElementById("busca").addEventListener("input", function (e) { proposicoes(e.target.value); });
    })
    .catch(function (e) {
      document.querySelector("main").prepend(el("p", "Não foi possível carregar os dados (" + e.message + ").", "ajuda"));
    });
})();
