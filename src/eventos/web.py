"""Interface web do ARA 543: um convite de papel com lista de presença.

O objeto é o convite — papel creme com borda dupla dourada, selo de cera,
caligrafia serifada e a lista de RSVP riscada à mão. Nada de painel genérico.
HTML/CSS/JS inline, sem CDN nem fonte externa.
"""

PAGINA = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ARA 543 · Eventos — convite e lista de presença</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#3d4a3a;
 background-image:radial-gradient(#46543f 1px,transparent 1px);background-size:22px 22px;
 font-family:Georgia,'Times New Roman',serif;color:#4a3f30;padding:28px 14px}
.convite{max-width:860px;margin:0 auto;background:#fdf8ee;border:3px double #b08d4f;
 outline:1px solid #d9c9a3;outline-offset:7px;padding:34px 42px 30px;position:relative;
 box-shadow:0 18px 44px rgba(0,0,0,.45)}
.selo{position:absolute;top:-24px;right:34px;width:74px;height:74px;border-radius:50%;
 background:radial-gradient(circle at 35% 32%,#c96a5e,#8e352c 68%);color:#f6e3c8;
 display:flex;align-items:center;justify-content:center;font-size:22px;
 box-shadow:0 4px 10px rgba(0,0,0,.35);transform:rotate(8deg)}
.ara{text-align:center;letter-spacing:.42em;font-size:11px;color:#b08d4f;text-transform:uppercase}
h1{text-align:center;font-weight:normal;font-size:34px;margin:10px 0 2px}
.sub{text-align:center;font-style:italic;color:#8a7a5f;margin:0 0 4px}
.filete{text-align:center;color:#b08d4f;margin:12px 0}.filete::before,.filete::after{content:" — "}
.numeros{display:flex;flex-wrap:wrap;justify-content:center;gap:8px 26px;font-size:15px;margin:8px 0}
.numeros b{font-size:20px;color:#7a5c22}
h2{font-weight:normal;font-size:20px;border-bottom:1px solid #d9c9a3;padding-bottom:4px;margin:24px 0 10px}
ul.presenca{list-style:none;margin:0;padding:0;columns:2;column-gap:44px}
ul.presenca li{padding:3px 0;border-bottom:1px dotted #d9c9a3;break-inside:avoid;font-size:15px}
.marca{display:inline-block;width:20px;text-align:center}
.ok{color:#7a9e43}.pend{color:#d9a441}.nao{color:#b5544a;text-decoration:line-through}
.acomp{color:#8a7a5f;font-size:13px}
table{width:100%;border-collapse:collapse;font-size:14.5px}
td,th{padding:5px 6px;border-bottom:1px dotted #d9c9a3;text-align:left}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
.alerta{background:#f7ead2;border-left:4px solid #d9a441;padding:8px 12px;margin:6px 0;font-size:14.5px}
form{display:flex;flex-wrap:wrap;gap:8px;align-items:end;margin-top:10px}
label{font-size:12.5px;color:#8a7a5f;display:block}
input,select{font:inherit;font-size:15px;padding:6px 8px;background:#fffdf6;
 border:1px solid #cbb98d;border-radius:3px;color:#4a3f30}
button{font:inherit;background:#8e352c;color:#fdf8ee;border:0;border-radius:3px;
 padding:8px 18px;cursor:pointer}button:hover{background:#a54439}
.rodape{text-align:center;color:#8a7a5f;font-size:13px;font-style:italic;margin-top:26px}
@media(max-width:640px){ul.presenca{columns:1}.convite{padding:26px 20px}}
</style></head><body>
<main class="convite">
 <div class="selo" aria-hidden="true">543</div>
 <p class="ara">Ara · 543 · Eventos</p>
 <h1 id="titulo">Carregando o convite…</h1>
 <p class="sub" id="quando"></p>
 <p class="filete">❦</p>
 <div class="numeros" id="numeros"></div>
 <h2>Lista de presença</h2>
 <ul class="presenca" id="presenca"></ul>
 <form id="novo">
  <span><label for="nome">Novo convidado</label><input id="nome" required size="22" placeholder="Nome"></span>
  <span><label for="status">Resposta</label><select id="status">
   <option value="confirmado">confirmado</option><option value="pendente">pendente</option>
   <option value="recusado">recusado</option></select></span>
  <span><label for="acomp">Acompanhantes</label><input id="acomp" type="number" min="0" max="9" value="0" style="width:64px"></span>
  <button type="submit">Acrescentar à lista</button>
 </form>
 <h2>Fornecedores e orçamento</h2>
 <table><thead><tr><th>Fornecedor</th><th>Serviço</th><th class="n">Custo</th>
 <th class="n">Pago</th><th class="n">Restante</th><th>Contrato</th></tr></thead>
 <tbody id="fornecedores"></tbody></table>
 <h2>Antes da festa</h2>
 <div id="alertas"></div>
 <p class="rodape">Convite guardado só nesta máquina — nenhum dado sai daqui.
 Confirme presença com quem organiza; esta lista é sua cópia de trabalho.</p>
</main>
<script>
let evento=null;
const brl=v=>"R$ "+v.toLocaleString("pt-BR",{minimumFractionDigits:2});
const marca={confirmado:'<span class="marca ok">✓</span>',pendente:'<span class="marca pend">?</span>',
 recusado:'<span class="marca nao">✗</span>'};
function desenhar(d){
 evento=d.evento;const r=d.resumo;
 document.getElementById("titulo").textContent=evento.nome;
 document.getElementById("quando").textContent=
  new Date(evento.data+"T12:00").toLocaleDateString("pt-BR",{weekday:"long",day:"numeric",month:"long",year:"numeric"})
  +" · "+evento.local+(r.dias_para_o_evento!==null?" · faltam "+r.dias_para_o_evento+" dias":"");
 document.getElementById("numeros").innerHTML=
  "<span><b>"+r.pessoas_confirmadas+"</b> pessoas confirmadas</span>"+
  "<span><b>"+r.pendentes+"</b> sem resposta</span>"+
  "<span><b>"+r.mesas_necessarias+"</b> mesas de 8</span>"+
  "<span><b>"+brl(r.restante)+"</b> a pagar</span>"+
  "<span><b>"+r.tarefas_feitas+"/"+r.tarefas_total+"</b> tarefas feitas</span>";
 document.getElementById("presenca").innerHTML=evento.convidados.map(c=>
  "<li>"+marca[c.status]+"<span class='"+(c.status==="recusado"?"nao":"")+"'>"+c.nome+"</span>"+
  (c.acompanhantes?' <span class="acomp">+'+c.acompanhantes+"</span>":"")+"</li>").join("");
 document.getElementById("fornecedores").innerHTML=evento.fornecedores.map(f=>
  "<tr><td>"+f.nome+"</td><td>"+f.servico+"</td><td class='n'>"+brl(f.custo)+
  "</td><td class='n'>"+brl(f.pago)+"</td><td class='n'>"+brl(f.custo-f.pago)+
  "</td><td>"+(f.contrato?"assinado":"<b>falta</b>")+"</td></tr>").join("");
 document.getElementById("alertas").innerHTML=r.alertas.length?
  r.alertas.map(a=>'<p class="alerta">'+a+"</p>").join(""):'<p class="alerta">Tudo em ordem por aqui. 🎉</p>';
}
fetch("/api/demo").then(r=>r.json()).then(desenhar);
document.getElementById("novo").addEventListener("submit",e=>{
 e.preventDefault();
 evento.convidados.push({nome:document.getElementById("nome").value,
  status:document.getElementById("status").value,
  acompanhantes:+document.getElementById("acomp").value,mesa:""});
 fetch("/api/analisar",{method:"POST",headers:{"Content-Type":"application/json"},
  body:JSON.stringify(evento)}).then(r=>r.json()).then(desenhar);
 e.target.reset();
});
</script></body></html>
"""
