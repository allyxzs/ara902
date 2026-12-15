"""Página do barômetro de latão: mostrador circular com agulha, cartas
de cenário (otimista/base/pessimista) e histograma. Inline, sem CDN."""

PAGINA_HTML = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 902 — Barômetro de Cenários</title>
<style>
  *{box-sizing:border-box}
  body{margin:0;font-family:Georgia,'Times New Roman',serif;color:#4a3418;
    background:#e9dcc0;background-image:radial-gradient(circle at 50% 0,#f4ead2 0,transparent 60%)}
  .mesa{max-width:980px;margin:26px auto;padding:26px 30px 34px}
  .cabeca{text-align:center}
  .cabeca h1{margin:0;font-size:31px;letter-spacing:2px;text-transform:uppercase}
  .cabeca p{margin:6px 0 0;font-style:italic;color:#7a5c2e}
  .aviso{font-family:ui-monospace,Menlo,monospace;font-size:12.5px;background:#fff3cf;
    border:1px dashed #a8842c;border-radius:4px;padding:8px 12px;margin:16px 0;text-align:center}
  .palco{display:grid;grid-template-columns:340px 1fr;gap:26px;align-items:start}
  @media(max-width:760px){.palco{grid-template-columns:1fr}}
  .barometro{background:radial-gradient(circle at 50% 42%,#fdf6df 0 58%,#e8d5a8 59% 68%,#b08a3e 69% 78%,#7a5c2e 79%);
    border-radius:50%;aspect-ratio:1;position:relative;box-shadow:0 16px 34px rgba(74,52,24,.4),inset 0 0 0 3px #5e451f}
  .barometro svg{position:absolute;inset:0;width:100%;height:100%}
  .leitura{text-align:center;margin-top:12px;font-family:ui-monospace,monospace;font-size:13px}
  .leitura b{font-size:19px}
  .cartas{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
  .carta{background:#fffaf0;border:1px solid #c9b48a;border-radius:8px;padding:16px 14px;text-align:center;
    box-shadow:0 8px 16px rgba(74,52,24,.25)}
  .carta:nth-child(1){transform:rotate(-2deg)} .carta:nth-child(2){transform:translateY(-6px)}
  .carta:nth-child(3){transform:rotate(2deg)}
  .carta .naipe{font-size:26px}
  .carta h3{margin:6px 0 2px;font-size:14px;letter-spacing:2px;text-transform:uppercase}
  .carta .valor{font-family:ui-monospace,monospace;font-size:20px;font-weight:bold}
  .carta small{color:#7a5c2e;font-family:ui-monospace,monospace;font-size:11px}
  .pessimista{border-top:6px solid #b03a2e}.base{border-top:6px solid #a8842c}.otimista{border-top:6px solid #2e6f5e}
  h2{letter-spacing:2px;text-transform:uppercase;font-size:15px;color:#7a5c2e;margin:26px 0 10px}
  .hist{display:flex;align-items:flex-end;gap:3px;height:150px;border-bottom:2px solid #4a3418;padding:0 4px}
  .hist i{flex:1;background:#2e6f5e;border-radius:3px 3px 0 0;min-height:2px}
  .hist i.neg{background:#b03a2e}
  .sens{font-family:ui-monospace,monospace;font-size:13px;width:100%;border-collapse:collapse}
  .sens td,.sens th{padding:6px 8px;border-bottom:1px solid #d8c69a;text-align:left}
  .sens th{color:#7a5c2e;letter-spacing:1px}
  form.premissas{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin-top:8px}
  form.premissas label{font-size:12.5px;letter-spacing:1px;text-transform:uppercase;color:#7a5c2e}
  form.premissas input{width:100%;margin-top:4px;font-family:ui-monospace,monospace;font-size:15px;
    padding:8px;border:1px solid #c9b48a;border-radius:4px;background:#fffaf0;color:#4a3418}
  button{margin-top:14px;background:#7a5c2e;color:#fdf6df;border:2px solid #5e451f;border-radius:6px;
    font-family:Georgia,serif;font-size:16px;letter-spacing:1px;padding:9px 24px;cursor:pointer}
  button:hover{background:#8f6d38}
  .erro{color:#b03a2e;font-family:ui-monospace,monospace;font-size:13px;margin-top:8px}
  footer{margin-top:28px;text-align:center;color:#7a5c2e;font-style:italic;font-size:13px}
</style>
</head>
<body>
<div class="mesa">
  <div class="cabeca">
    <h1>Barômetro · ARA 902</h1>
    <p>Previsão &amp; Cenários — futuros prováveis, sinais fracos e apostas, com a agulha à mostra.</p>
  </div>
  <div class="aviso">⚠ Modelo de brinquedo (Monte Carlo com seed fixa sobre as suas premissas):
  não é previsão real, não usa dados ao vivo nem rede. Roda só aqui (127.0.0.1:9020).</div>

  <div class="palco">
    <div>
      <div class="barometro"><svg viewBox="0 0 200 200" id="mostrador"></svg></div>
      <div class="leitura">mediana (p50)<br><b id="mediana">—</b><br>
      <span id="prob"></span></div>
    </div>
    <div>
      <div class="cartas">
        <div class="carta pessimista"><div class="naipe">🌧</div><h3>Pessimista</h3>
          <div class="valor" id="p10">—</div><small>percentil 10</small></div>
        <div class="carta base"><div class="naipe">⛅</div><h3>Base</h3>
          <div class="valor" id="p50">—</div><small>mediana · p50</small></div>
        <div class="carta otimista"><div class="naipe">☀</div><h3>Otimista</h3>
          <div class="valor" id="p90">—</div><small>percentil 90</small></div>
      </div>
      <h2>Distribuição simulada</h2>
      <div class="hist" id="hist"></div>
      <h2>Sensibilidade da mediana (+10% em cada premissa)</h2>
      <table class="sens"><thead><tr><th>Premissa</th><th>Δ mediana</th><th>Nova mediana</th></tr></thead>
      <tbody id="sens"></tbody></table>
    </div>
  </div>

  <h2>Suas premissas (o brinquedo obedece a elas)</h2>
  <form class="premissas" id="form">
    <label>Receita base<input name="receita_base" type="number" step="any" value="100000"></label>
    <label>Crescimento médio %<input name="crescimento_medio_pct" type="number" step="any" value="8"></label>
    <label>Desvio do crescimento %<input name="crescimento_desvio_pct" type="number" step="any" value="12"></label>
    <label>Custo médio<input name="custo_medio" type="number" step="any" value="82000"></label>
    <label>Desvio do custo<input name="custo_desvio" type="number" step="any" value="6000"></label>
    <label>Prob. de choque %<input name="choque_prob_pct" type="number" step="any" value="10"></label>
    <label>Magnitude do choque %<input name="choque_magnitude_pct" type="number" step="any" value="25"></label>
    <label>Seed<input name="seed" type="number" step="1" value="902"></label>
    <label>Simulações (n)<input name="n" type="number" step="100" value="10000"></label>
  </form>
  <button id="simular">Girar a agulha</button>
  <div class="erro" id="erro"></div>
  <footer>Agulha = mediana entre p10 e p90 · vermelho no histograma = faixas até zero · mesma seed, mesmo resultado</footer>
</div>
<script>
const fmt=v=>v.toLocaleString('pt-BR',{maximumFractionDigits:0});
function mostrador(r){
  // agulha: -110° (p10) a +110° (p90), mediana posicionada na escala
  const p10=r.resumo.p10,p50=r.resumo.mediana_p50,p90=r.resumo.p90;
  const frac=p90>p10?Math.min(1,Math.max(0,(p50-p10)/(p90-p10))):0.5;
  const ang=(-110+frac*220)*Math.PI/180;
  const x=100+Math.sin(ang)*62,y=100-Math.cos(ang)*62;
  let marcas='';
  const rotulos=['TEMPESTADE','CHUVA','VARIÁVEL','BOM TEMPO','SECO'];
  rotulos.forEach((t,i)=>{
    const a=(-110+i*55)*Math.PI/180;
    const tx=100+Math.sin(a)*78,ty=100-Math.cos(a)*78;
    marcas+='<text x="'+tx.toFixed(1)+'" y="'+ty.toFixed(1)+'" font-family="Georgia,serif" font-size="7.5" '+
      'letter-spacing="1" fill="#5e451f" text-anchor="middle">'+t+'</text>';
    const x1=100+Math.sin(a)*66,y1=100-Math.cos(a)*66,x2=100+Math.sin(a)*72,y2=100-Math.cos(a)*72;
    marcas+='<line x1="'+x1.toFixed(1)+'" y1="'+y1.toFixed(1)+'" x2="'+x2.toFixed(1)+'" y2="'+y2.toFixed(1)+'" stroke="#5e451f" stroke-width="1.6"/>';
  });
  document.getElementById('mostrador').innerHTML=marcas+
    '<line x1="100" y1="100" x2="'+x.toFixed(1)+'" y2="'+y.toFixed(1)+'" stroke="#b03a2e" stroke-width="3" stroke-linecap="round"/>'+
    '<circle cx="100" cy="100" r="7" fill="#7a5c2e" stroke="#5e451f" stroke-width="2"/>'+
    '<text x="100" y="140" font-family="Georgia,serif" font-size="8" letter-spacing="2" fill="#7a5c2e" text-anchor="middle">ARA 902</text>';
}
function desenhar(r){
  mostrador(r);
  document.getElementById('mediana').textContent=fmt(r.resumo.mediana_p50);
  document.getElementById('prob').textContent=
    'prob. positivo nas premissas: '+r.resumo.prob_positivo_pct.toFixed(1)+'% · n='+r.premissas.n+' · seed='+r.premissas.seed;
  document.getElementById('p10').textContent=fmt(r.cenarios.pessimista_p10);
  document.getElementById('p50').textContent=fmt(r.cenarios.base_p50);
  document.getElementById('p90').textContent=fmt(r.cenarios.otimista_p90);
  const maior=Math.max(...r.histograma.map(f=>f.contagem));
  document.getElementById('hist').innerHTML=r.histograma.map(f=>
    '<i class="'+(f.fim<=0?'neg':'')+'" title="'+fmt(f.inicio)+' a '+fmt(f.fim)+': '+f.contagem+
    '" style="height:'+(f.contagem/maior*100).toFixed(1)+'%"></i>').join('');
  document.getElementById('sens').innerHTML=r.sensibilidade.map(s=>
    '<tr><td>'+s.premissa+'</td><td>'+(s.delta_mediana>=0?'+':'')+fmt(s.delta_mediana)+
    '</td><td>'+fmt(s.mediana_nova)+'</td></tr>').join('');
}
async function simular(premissas){
  const erro=document.getElementById('erro'); erro.textContent='';
  const r=await fetch('/api/simular',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify(premissas||{})});
  const dados=await r.json();
  if(!r.ok){ erro.textContent='O barômetro recusou: '+(dados.erro||r.status); return; }
  desenhar(dados);
}
document.getElementById('simular').onclick=()=>{
  const premissas={};
  for(const campo of document.querySelectorAll('#form input')){
    premissas[campo.name]=Number(campo.value);
  }
  simular(premissas);
};
simular({});
</script>
</body>
</html>
"""
