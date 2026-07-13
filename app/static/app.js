(() => {
  "use strict";

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
  const todayISO = () => new Date().toISOString().slice(0, 10);
  const formatMoney = value => new Intl.NumberFormat("fr-HT", { style: "currency", currency: "HTG", maximumFractionDigits: 0 }).format(Number(value || 0));
  const formatNumber = value => new Intl.NumberFormat("fr-FR", { maximumFractionDigits: 2 }).format(Number(value || 0));
  const formatDate = value => value ? new Intl.DateTimeFormat("fr-FR", { day: "2-digit", month: "short", year: "numeric" }).format(new Date(`${String(value).slice(0,10)}T12:00:00`)) : "—";
  const escapeHTML = value => String(value ?? "").replace(/[&<>"']/g, ch => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#039;"}[ch]));
  const escapeAttr = value => escapeHTML(value).replace(/`/g, "&#096;");

  const ROLE_LABELS = { admin:"Administrateur", direction:"Direction", collecte:"Collecte & tournées", tri:"Tri & stocks", compta:"Comptabilité" };
  const NAV_ITEMS = [
    { section:"Pilotage", key:"dashboard", label:"Tableau de bord", icon:"▦", roles:["admin","direction","collecte","tri","compta"] },
    { section:"Organisation", key:"members", label:"Membres", icon:"👥", roles:["admin","direction"] },
    { section:"Organisation", key:"employees", label:"Employés & accès", icon:"🔐", roles:["admin"] },
    { section:"Opérations", key:"collections", label:"Demandes de collecte", icon:"📥", roles:["admin","direction","collecte"] },
    { section:"Opérations", key:"routes", label:"Tournées", icon:"🚛", roles:["admin","direction","collecte"] },
    { section:"Opérations", key:"weighings", label:"Pesées", icon:"⚖️", roles:["admin","direction","collecte","tri"] },
    { section:"Valorisation", key:"sorting", label:"Lots de tri", icon:"🗂️", roles:["admin","direction","tri"] },
    { section:"Valorisation", key:"stock", label:"Stocks", icon:"📦", roles:["admin","direction","tri","compta"] },
    { section:"Gestion", key:"finance", label:"Finances", icon:"💰", roles:["admin","direction","compta"] },
    { section:"Gestion", key:"equipment", label:"Équipements", icon:"🛠️", roles:["admin","direction","collecte","tri"] },
    { section:"Gestion", key:"incidents", label:"Incidents & sécurité", icon:"⚠️", roles:["admin","direction","collecte","tri"] },
    { section:"Contrôle", key:"reports", label:"Rapports", icon:"📊", roles:["admin","direction","compta"] },
    { section:"Contrôle", key:"audit", label:"Journal d’audit", icon:"🧾", roles:["admin","direction"] }
  ];

  const MODULES = {
    members: {
      title:"Membres", subtitle:"Registre numérique officiel de la coopérative.", singular:"membre",
      columns:[["code","Matricule"],["name","Nom complet"],["cell","Cellule"],["category","Catégorie"],["shares","Parts"],["status","Statut"],["joined","Adhésion"]],
      fields:[
        f("code","Matricule",{default:()=>`COE-${String(Date.now()).slice(-5)}`}), f("name","Nom complet"), f("phone","Téléphone"), f("cell","Cellule locale"),
        f("category","Catégorie",{type:"select",options:["Membre travailleur","Membre associé","Membre fondateur"]}), f("shares","Nombre de parts",{type:"number",min:0}),
        f("status","Statut",{type:"select",options:["Actif","Suspendu","Démissionnaire","Exclu"]}), f("joined","Date d’adhésion",{type:"date",default:todayISO})
      ]
    },
    collections: {
      title:"Demandes de collecte", subtitle:"Demandes ponctuelles, abonnements et collectes institutionnelles.", singular:"demande",
      columns:[["code","Référence"],["client","Client"],["zone","Zone"],["type","Déchets"],["date","Date prévue"],["volume","Volume kg"],["status","Statut"]],
      fields:[
        f("code","Référence",{default:()=>`COL-${new Date().getFullYear()}-${String(Date.now()).slice(-4)}`}),f("client","Client"),f("phone","Téléphone"),f("zone","Zone"),
        f("type","Type de déchets",{type:"select",options:["Plastique","Plastique & carton","Carton","Déchets organiques","Mixte","Métaux","Verre"]}),
        f("frequency","Fréquence",{type:"select",options:["Ponctuelle","Hebdomadaire","Mensuelle","Sur abonnement"]}),f("date","Date prévue",{type:"date",default:todayISO}),
        f("volume","Volume estimé (kg)",{type:"number",min:0}),f("status","Statut",{type:"select",options:["Reçue","Planifiée","En cours","Terminée","Annulée"]})
      ]
    },
    routes: {
      title:"Tournées", subtitle:"Circuits, équipes, véhicules et carburant.", singular:"tournée",
      columns:[["code","Référence"],["date","Date"],["zone","Zone"],["vehicle","Véhicule"],["driver","Chauffeur"],["stops","Arrêts"],["fuel","Carburant L"],["status","Statut"]],
      fields:[
        f("code","Référence",{default:()=>`TRN-${new Date().getFullYear()}-${String(Date.now()).slice(-3)}`}),f("date","Date",{type:"date",default:todayISO}),f("zone","Zone"),f("vehicle","Véhicule"),
        f("driver","Chauffeur"),f("team","Équipe"),f("stops","Nombre d’arrêts",{type:"number",min:0}),f("fuel","Carburant attribué (L)",{type:"number",min:0}),
        f("status","Statut",{type:"select",options:["Planifiée","En cours","Terminée","Annulée"]})
      ]
    },
    weighings: {
      title:"Pesées", subtitle:"Réception, double contrôle et calcul automatique du poids net.", singular:"pesée",
      columns:[["code","Référence"],["route","Tournée"],["gross","Poids brut"],["tare","Tare"],["net","Poids net"],["material","Matière"],["agent","Agent"],["status","Statut"]],
      fields:[
        f("code","Référence",{default:()=>`PES-${new Date().getFullYear()}-${String(Date.now()).slice(-3)}`}),f("route","Code de la tournée"),f("gross","Poids brut (kg)",{type:"number",min:0}),
        f("tare","Tare véhicule (kg)",{type:"number",min:0}),f("material","Matière dominante"),f("agent","Agent de pesée"),f("date","Date",{type:"date",default:todayISO}),
        f("status","Statut",{type:"select",options:["Brouillon","À valider","Validée","Rejetée"]})
      ]
    },
    sorting: {
      title:"Lots de tri", subtitle:"Rendement, rejets et matières récupérées.", singular:"lot de tri",
      columns:[["code","Lot"],["weighing","Pesée"],["received","Reçu kg"],["recovered","Récupéré kg"],["rejected","Rejet kg"],["category","Catégories"],["team","Équipe"],["status","Statut"]],
      fields:[
        f("code","Référence lot",{default:()=>`TRI-${new Date().getFullYear()}-${String(Date.now()).slice(-3)}`}),f("weighing","Code de la pesée"),f("received","Poids reçu (kg)",{type:"number",min:0}),
        f("recovered","Poids récupéré (kg)",{type:"number",min:0}),f("category","Catégories récupérées"),f("team","Équipe de tri"),f("date","Date",{type:"date",default:todayISO}),
        f("status","Statut",{type:"select",options:["À traiter","En traitement","Terminé","Rejeté"]})
      ]
    },
    stock: {
      title:"Stocks", subtitle:"Matières entrantes, produits, consommables et EPI.", singular:"article de stock",
      columns:[["code","Code"],["item","Article"],["category","Catégorie"],["quantity","Quantité"],["unit","Unité"],["min","Seuil"],["location","Emplacement"],["status","Statut"]],
      fields:[
        f("code","Code stock"),f("item","Désignation"),f("category","Catégorie",{type:"select",options:["Déchet entrant","Matière triée","Produit semi-fini","Produit fini","EPI"]}),
        f("quantity","Quantité",{type:"number",min:0}),f("unit","Unité",{type:"select",options:["kg","tonnes","sacs","unités","paires"]}),f("min","Seuil minimum",{type:"number",min:0}),
        f("location","Emplacement"),f("status","Statut",{type:"select",options:["Disponible","Réservé","Stock faible","Épuisé"]})
      ]
    },
    finance: {
      title:"Finances", subtitle:"Recettes, dépenses, modes de paiement et validation.", singular:"écriture",
      columns:[["code","Pièce"],["type","Type"],["category","Catégorie"],["label","Libellé"],["amount","Montant"],["method","Mode"],["date","Date"],["status","Statut"]],
      fields:[
        f("code","Référence",{default:()=>`OP-${new Date().getFullYear()}-${String(Date.now()).slice(-4)}`}),f("type","Type",{type:"select",options:["Recette","Dépense"]}),f("category","Catégorie"),f("label","Libellé"),
        f("amount","Montant",{type:"number",min:0}),f("currency","Devise",{type:"select",options:["HTG","USD"]}),f("method","Mode de paiement",{type:"select",options:["Caisse","Virement","MonCash","NatCash","Chèque"]}),
        f("date","Date",{type:"date",default:todayISO}),f("status","Statut",{type:"select",options:["Brouillon","En attente","Validée","Annulée"]})
      ]
    },
    equipment: {
      title:"Équipements", subtitle:"Inventaire, affectation et maintenance préventive.", singular:"équipement",
      columns:[["code","Inventaire"],["name","Équipement"],["type","Type"],["location","Emplacement"],["condition","État"],["nextMaintenance","Prochaine maintenance"],["assigned","Responsable"],["status","Statut"]],
      fields:[
        f("code","Numéro d’inventaire"),f("name","Désignation"),f("type","Type",{type:"select",options:["Véhicule","Machine","Pesage","Informatique","EPI","Énergie"]}),f("location","Emplacement"),
        f("condition","État",{type:"select",options:["Bon","À surveiller","À réparer","Hors service"]}),f("nextMaintenance","Prochaine maintenance",{type:"date"}),f("assigned","Responsable"),
        f("status","Statut",{type:"select",options:["En service","En maintenance","Hors service","Réformé"]})
      ]
    },
    incidents: {
      title:"Incidents & sécurité", subtitle:"Accidents, pannes, exposition et mesures correctives.", singular:"incident",
      columns:[["code","Référence"],["type","Type"],["location","Lieu"],["person","Personne/équipe"],["date","Date"],["severity","Gravité"],["action","Mesure"],["status","Statut"]],
      fields:[
        f("code","Référence",{default:()=>`INC-${new Date().getFullYear()}-${String(Date.now()).slice(-3)}`}),f("type","Type d’incident",{type:"select",options:["Accident mineur","Accident grave","Panne véhicule","Panne machine","Déversement","Exposition"]}),
        f("location","Lieu"),f("person","Personne ou équipe concernée"),f("date","Date",{type:"date",default:todayISO}),f("severity","Gravité",{type:"select",options:["Faible","Moyenne","Élevée","Critique"]}),
        f("action","Mesure corrective",{type:"textarea",full:true}),f("status","Statut",{type:"select",options:["Signalé","En suivi","Clôturé"]})
      ]
    },
    employees: {
      title:"Employés & accès", subtitle:"Comptes, rôles et état des accès au portail.", singular:"employé",
      columns:[["name","Nom"],["email","Courriel"],["role","Rôle"],["cell","Affectation"],["status","Statut"]],
      fields:[
        f("name","Nom complet"),f("email","Courriel",{type:"email"}),f("password","Mot de passe initial",{type:"password",editOptional:true}),
        f("role","Rôle",{type:"select",options:["admin","direction","collecte","tri","compta"]}),f("cell","Affectation"),f("status","Statut",{type:"select",options:["Actif","Inactif"]})
      ]
    }
  };

  function f(key,label,options={}) { return {key,label,required:true,...options}; }

  const state = { user:null, currentModule:"dashboard", rows:[], dashboard:null, modal:null, confirmAction:null };

  async function api(path, options={}) {
    const response = await fetch(path, {
      credentials:"same-origin",
      headers:{"Content-Type":"application/json", ...(options.headers||{})},
      ...options
    });
    if(response.status === 204) return null;
    const data = await response.json().catch(()=>({detail:"Réponse serveur invalide"}));
    if(!response.ok) {
      if(response.status === 401 && state.user) leaveApp();
      throw new Error(data.detail || data.message || "Erreur serveur");
    }
    return data;
  }

  function initials(name){ return name.split(/\s+/).slice(0,2).map(x=>x[0]).join("").toUpperCase(); }
  function badgeClass(value){
    const text=String(value||"").toLowerCase();
    if(/actif|validée|terminée|disponible|clôturé|en service|recette/.test(text)) return "success";
    if(/attente|planifiée|traitement|surveiller|suivi|faible|brouillon/.test(text)) return "warning";
    if(/annulée|rejetée|épuisé|hors service|critique|dépense|suspendu|inactif/.test(text)) return "danger";
    if(/cours|reçue|signalé|maintenance/.test(text)) return "info";
    return "neutral";
  }
  function toast(message,type="success"){
    const el=document.createElement("div");el.className=`toast ${type==="success"?"":type}`;el.textContent=message;$("#toastContainer").appendChild(el);setTimeout(()=>el.remove(),3500);
  }

  function openLogin(){ $("#loginOverlay").classList.remove("hidden");$("#loginEmail").focus(); }
  function closeLogin(){ $("#loginOverlay").classList.add("hidden");$("#loginError").classList.add("hidden"); }

  async function login(email,password){
    try{
      state.user=await api("/api/auth/login",{method:"POST",body:JSON.stringify({email,password})});
      closeLogin();enterApp();toast("Connexion réussie.");
    }catch(error){ $("#loginError").textContent=error.message;$("#loginError").classList.remove("hidden"); }
  }

  async function restoreSession(){
    try{
      const config = await api("/api/public-config");
      const demoBox = $(".demo-accounts");
      if(demoBox) demoBox.classList.toggle("hidden", !config.demo_mode);
    }catch{}
    try{ state.user=await api("/api/auth/me");enterApp(); }catch{ /* visiteur non connecté */ }
  }

  function enterApp(){
    $("#publicSite").classList.add("hidden");$("#app").classList.remove("hidden");
    $("#sidebarName").textContent=state.user.name;$("#sidebarRole").textContent=ROLE_LABELS[state.user.role];$("#sidebarAvatar").textContent=initials(state.user.name);
    $("#currentDate").textContent=new Intl.DateTimeFormat("fr-FR",{weekday:"short",day:"2-digit",month:"short",year:"numeric"}).format(new Date());
    renderNav();loadNotifications();navigate("dashboard");
  }
  function leaveApp(){ state.user=null;$("#app").classList.add("hidden");$("#publicSite").classList.remove("hidden");$("#notificationPanel").classList.remove("open"); }
  async function logout(){ try{await api("/api/auth/logout",{method:"POST"});}catch{} leaveApp();toast("Session fermée."); }

  function renderNav(){
    let section="";
    $("#sidebarNav").innerHTML=NAV_ITEMS.filter(i=>i.roles.includes(state.user.role)).map(i=>{
      const heading=i.section!==section?`<div class="nav-section">${i.section}</div>`:"";section=i.section;
      return `${heading}<button data-nav="${i.key}"><span>${i.icon}</span><span>${i.label}</span></button>`;
    }).join("");
  }
  function setPage(title,subtitle){$("#pageTitle").textContent=title;$("#pageSubtitle").textContent=subtitle;}

  async function navigate(module){
    const item=NAV_ITEMS.find(i=>i.key===module);
    if(item&&!item.roles.includes(state.user.role)){toast("Accès refusé pour votre rôle.","error");return;}
    state.currentModule=module;$$('#sidebarNav button').forEach(b=>b.classList.toggle("active",b.dataset.nav===module));$("#sidebar").classList.remove("open");
    try{
      if(module==="dashboard") return await renderDashboard();
      if(module==="reports") return renderReports();
      if(module==="audit") return await renderAudit();
      return await renderModule(module);
    }catch(error){ $("#workspace").innerHTML=`<section class="panel"><h2>Impossible de charger ce module</h2><p class="muted">${escapeHTML(error.message)}</p></section>`;toast(error.message,"error"); }
  }

  async function renderDashboard(){
    setPage("Tableau de bord",`Bienvenue, ${state.user.name}. Vue synthétique des opérations COEVAD.`);
    state.dashboard=await api("/api/dashboard");const d=state.dashboard;
    $("#workspace").innerHTML=`
      <section class="kpi-grid">
        ${kpi("🚛","Poids collecté",`${formatNumber(d.net_collected)} kg`,"Total enregistré")}
        ${kpi("♻️","Taux de valorisation",`${formatNumber(d.valorization_rate)} %`,"Objectif : 75 %")}
        ${kpi("📥","Demandes actives",d.active_requests,"À traiter")}
        ${kpi("💰","Solde validé",formatMoney(d.balance),"Recettes - dépenses")}
      </section>
      <section class="dashboard-grid">
        <article class="panel"><div class="panel-head"><div><h2>Collecte et valorisation</h2><p>Évolution des volumes</p></div><span class="panel-badge">Kilogrammes</span></div><div class="chart-wrap"><canvas id="operationsChart"></canvas></div></article>
        <article class="panel"><div class="panel-head"><div><h2>Actions rapides</h2><p>Selon vos autorisations</p></div></div><div class="quick-actions">${quickActions()}</div></article>
      </section>
      <section class="dashboard-grid">
        <article class="panel"><div class="panel-head"><div><h2>Activité récente</h2><p>Actions enregistrées côté serveur</p></div>${["admin","direction"].includes(state.user.role)?'<button class="btn btn-light btn-small" data-nav="audit">Voir le journal</button>':""}</div><div class="activity-feed">${auditRows(d.recent_audit)}</div></article>
        <article class="panel"><div class="panel-head"><div><h2>Alertes prioritaires</h2><p>Points nécessitant une action</p></div></div><div class="activity-feed">${alertRows(d.alerts)}</div></article>
      </section>`;
    setTimeout(()=>drawOperationsChart(d.chart),30);
  }
  function kpi(icon,label,value,trend){return `<article class="kpi-card"><div class="kpi-top"><span class="kpi-icon">${icon}</span><span class="kpi-trend">${trend}</span></div><strong>${value}</strong><small>${label}</small></article>`;}
  function quickActions(){
    const actions=[
      ["collections","📥","Nouvelle collecte","Enregistrer une demande",["admin","direction","collecte"]],
      ["routes","🚛","Planifier une tournée","Équipe et véhicule",["admin","direction","collecte"]],
      ["weighings","⚖️","Ajouter une pesée","Calcul du poids net",["admin","direction","collecte","tri"]],
      ["finance","💰","Saisir une opération","Recette ou dépense",["admin","direction","compta"]],
      ["incidents","⚠️","Signaler un incident","Sécurité et suivi",["admin","direction","collecte","tri"]],
      ["stock","📦","Mettre à jour le stock","Quantité et seuil",["admin","direction","tri"]]
    ].filter(a=>a[4].includes(state.user.role)).slice(0,4);
    return actions.map(a=>`<button class="quick-action" data-new="${a[0]}"><span>${a[1]}</span><strong>${a[2]}</strong><small>${a[3]}</small></button>`).join("");
  }
  function auditRows(rows){return rows.length?rows.map(a=>`<div class="activity-row"><span class="dot">🧾</span><div><strong>${escapeHTML(a.action)} — ${escapeHTML(a.module)}</strong><span>${escapeHTML(a.details)}</span></div><time>${formatDate(a.created_at)}</time></div>`).join(""):'<div class="table-empty">Aucune activité.</div>';}
  function alertRows(alerts){
    const rows=[
      ...alerts.low_stock.map(x=>({icon:"📦",title:`Stock faible : ${x.item}`,meta:`${formatNumber(x.quantity)} ${x.unit} disponibles`})),
      ...alerts.maintenance.map(x=>({icon:"🛠️",title:`Maintenance : ${x.name}`,meta:`Prévue le ${formatDate(x.next_maintenance)}`})),
      ...alerts.incidents.map(x=>({icon:"⚠️",title:`Incident ${x.code}`,meta:`${x.incident_type} — ${x.status}`}))
    ].slice(0,6);
    return rows.length?rows.map(r=>`<div class="activity-row"><span class="dot">${r.icon}</span><div><strong>${escapeHTML(r.title)}</strong><span>${escapeHTML(r.meta)}</span></div><span class="badge warning">Action</span></div>`).join(""):'<div class="table-empty">Aucune alerte prioritaire.</div>';
  }

  function drawOperationsChart(chart){
    const canvas=$("#operationsChart");if(!canvas)return;const rect=canvas.getBoundingClientRect(),dpr=window.devicePixelRatio||1;canvas.width=rect.width*dpr;canvas.height=rect.height*dpr;
    const ctx=canvas.getContext("2d");ctx.scale(dpr,dpr);const w=rect.width,h=rect.height,pad=38,max=Math.max(100,...chart.collected,...chart.recovered)*1.15;
    ctx.clearRect(0,0,w,h);ctx.strokeStyle="#dce8e1";ctx.lineWidth=1;ctx.font="11px sans-serif";ctx.fillStyle="#6b7b75";
    for(let i=0;i<=4;i++){const y=pad+(h-pad*2)*(i/4);ctx.beginPath();ctx.moveTo(pad,y);ctx.lineTo(w-pad,y);ctx.stroke();ctx.fillText(formatNumber(max-(max/4)*i),4,y+4);}
    const line=(data,color)=>{ctx.beginPath();data.forEach((v,i)=>{const x=pad+(w-pad*2)*(i/(data.length-1)),y=h-pad-(v/max)*(h-pad*2);i?ctx.lineTo(x,y):ctx.moveTo(x,y)});ctx.strokeStyle=color;ctx.lineWidth=3;ctx.stroke();data.forEach((v,i)=>{const x=pad+(w-pad*2)*(i/(data.length-1)),y=h-pad-(v/max)*(h-pad*2);ctx.beginPath();ctx.arc(x,y,4,0,Math.PI*2);ctx.fillStyle=color;ctx.fill();});};
    line(chart.collected,"#167355");line(chart.recovered,"#f3a53f");chart.labels.forEach((l,i)=>{const x=pad+(w-pad*2)*(i/(chart.labels.length-1));ctx.fillStyle="#6b7b75";ctx.fillText(l,x-10,h-10)});
  }

  async function renderModule(key){
    const config=MODULES[key];setPage(config.title,config.subtitle);state.rows=await api(`/api/resources/${key}`);
    $("#workspace").innerHTML=`${moduleSummary(key,state.rows)}<div class="page-toolbar"><div class="search-box">⌕ <input id="tableSearch" type="search" placeholder="Rechercher…"></div><div class="toolbar-actions"><button class="btn btn-light" data-export="${key}">Exporter CSV</button>${canWrite(key)?`<button class="btn btn-primary" data-add="${key}">+ Ajouter</button>`:""}</div></div><section class="data-card"><div class="table-wrap">${buildTable(key,state.rows)}</div></section>`;
  }
  function canWrite(key){
    const roles={members:["admin","direction"],employees:["admin"],collections:["admin","direction","collecte"],routes:["admin","direction","collecte"],weighings:["admin","direction","collecte","tri"],sorting:["admin","direction","tri"],stock:["admin","direction","tri"],finance:["admin","direction","compta"],equipment:["admin","direction","collecte","tri"],incidents:["admin","direction","collecte","tri"]};
    return roles[key]?.includes(state.user.role);
  }
  function moduleSummary(key,rows){
    let cards;if(key==="finance"){const rec=rows.filter(x=>x.type==="Recette"&&x.status==="Validée").reduce((s,x)=>s+Number(x.amount),0),dep=rows.filter(x=>x.type==="Dépense"&&x.status==="Validée").reduce((s,x)=>s+Number(x.amount),0);cards=[["Recettes validées",formatMoney(rec)],["Dépenses validées",formatMoney(dep)],["Solde",formatMoney(rec-dep)]];}
    else if(key==="stock") cards=[["Articles",rows.length],["Sous le seuil",rows.filter(x=>Number(x.quantity)<=Number(x.min)).length],["Emplacements",new Set(rows.map(x=>x.location)).size]];
    else if(key==="weighings") cards=[["Pesées",rows.length],["Poids net total",`${formatNumber(rows.reduce((s,x)=>s+Number(x.net||0),0))} kg`],["À valider",rows.filter(x=>x.status==="À valider").length]];
    else cards=[["Total",rows.length],["Actifs / ouverts",rows.filter(x=>!["Annulée","Clôturé","Inactif","Exclu"].includes(x.status)).length],["Source","PostgreSQL"]];
    return `<section class="module-summary">${cards.map(c=>`<article class="summary-card"><span>${c[0]}</span><strong>${c[1]}</strong></article>`).join("")}</section>`;
  }
  function buildTable(key,rows){
    const config=MODULES[key];if(!rows.length)return '<table class="data-table"><tbody><tr><td class="table-empty">Aucun enregistrement.</td></tr></tbody></table>';
    return `<table class="data-table"><thead><tr>${config.columns.map(c=>`<th>${c[1]}</th>`).join("")}<th>Actions</th></tr></thead><tbody>${rows.map(row=>`<tr>${config.columns.map(([field])=>`<td>${formatCell(field,row[field])}</td>`).join("")}<td class="actions">${canWrite(key)?`<button class="table-action" data-edit="${key}" data-id="${row.id}" title="Modifier">✎</button><button class="table-action delete" data-delete="${key}" data-id="${row.id}" title="Supprimer">🗑</button>`:'<span class="muted">Lecture</span>'}</td></tr>`).join("")}</tbody></table>`;
  }
  function formatCell(field,value){
    if(["status","severity","condition","type"].includes(field))return `<span class="badge ${badgeClass(value)}">${escapeHTML(value)}</span>`;
    if(["date","joined","nextMaintenance"].includes(field))return escapeHTML(formatDate(value));if(field==="amount")return formatMoney(value);
    if(["gross","tare","net","received","recovered","rejected","quantity","volume","fuel"].includes(field))return formatNumber(value);if(field==="role")return escapeHTML(ROLE_LABELS[value]||value);return escapeHTML(value??"—");
  }

  function buildField(field,existing){
    let value=existing?.[field.key];if(value===undefined&&field.default)value=typeof field.default==="function"?field.default():field.default;value=value??"";
    const required=field.editOptional&&existing?"":field.required?"required":"",cls=field.full?"full-field":"";
    if(field.type==="select")return `<label class="${cls}">${field.label}<select name="${field.key}" ${required}>${field.options.map(o=>`<option value="${escapeAttr(o)}" ${String(value)===String(o)?"selected":""}>${escapeHTML(ROLE_LABELS[o]||o)}</option>`).join("")}</select></label>`;
    if(field.type==="textarea")return `<label class="${cls}">${field.label}<textarea name="${field.key}" ${required}>${escapeHTML(value)}</textarea></label>`;
    return `<label class="${cls}">${field.label}<input name="${field.key}" type="${field.type||"text"}" value="${field.type==="password"?"":escapeAttr(value)}" ${field.min!==undefined?`min="${field.min}"`:""} ${required}></label>`;
  }
  function openForm(module,id=null){
    const config=MODULES[module],existing=id?state.rows.find(x=>String(x.id)===String(id)):null;state.modal={module,id};$("#modalTitle").textContent=existing?`Modifier ${config.singular}`:`Ajouter ${config.singular}`;$("#modalSubtitle").textContent=config.subtitle;
    $("#dynamicForm").innerHTML=config.fields.map(field=>buildField(field,existing)).join("")+`<div class="form-actions"><button type="button" class="btn btn-light" id="cancelForm">Annuler</button><button type="submit" class="btn btn-primary">${existing?"Enregistrer les modifications":"Créer l’enregistrement"}</button></div>`;$("#formOverlay").classList.remove("hidden");
  }
  function closeForm(){$("#formOverlay").classList.add("hidden");state.modal=null;}
  async function submitForm(form){
    const {module,id}=state.modal,raw=Object.fromEntries(new FormData(form).entries());Object.keys(raw).forEach(k=>{if(raw[k]==="")delete raw[k]});
    try{await api(`/api/resources/${module}${id?`/${id}`:""}`,{method:id?"PUT":"POST",body:JSON.stringify(raw)});closeForm();toast(id?"Modification enregistrée.":"Enregistrement créé.");await navigate(module);}catch(error){toast(error.message,"error");}
  }
  function requestDelete(module,id){
    const config=MODULES[module],item=state.rows.find(x=>String(x.id)===String(id));$("#confirmTitle").textContent=`Supprimer ${config.singular}`;$("#confirmMessage").textContent=`Confirmer la suppression de « ${item?.code||item?.name||item?.item||"cet enregistrement"} » ?`;
    state.confirmAction=async()=>{try{await api(`/api/resources/${module}/${id}`,{method:"DELETE"});closeConfirm();toast("Enregistrement supprimé.","warning");await navigate(module);}catch(error){closeConfirm();toast(error.message,"error");}};$("#confirmOverlay").classList.remove("hidden");
  }
  function closeConfirm(){$("#confirmOverlay").classList.add("hidden");state.confirmAction=null;}
  function filterTable(term){const table=$(".data-table");if(!table)return;$$('tbody tr',table).forEach(r=>r.style.display=r.textContent.toLowerCase().includes(term.toLowerCase())?"":"none");}
  function exportCSV(module){
    const config=MODULES[module],headers=config.columns.map(c=>c[1]),keys=config.columns.map(c=>c[0]);const csv=[headers,...state.rows.map(r=>keys.map(k=>String(r[k]??"").replaceAll('"','""')))].map(row=>row.map(v=>`"${v}"`).join(",")).join("\n");
    const blob=new Blob(["\uFEFF"+csv],{type:"text/csv;charset=utf-8"}),url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download=`coevad-${module}-${todayISO()}.csv`;a.click();URL.revokeObjectURL(url);toast("Export CSV généré.");
  }

  function renderReports(){setPage("Rapports","Exports opérationnels, financiers et environnementaux.");const cards=[["Rapport des collectes","Demandes et volumes estimés.","collections"],["Rapport des pesées","Poids brut, tare et poids net.","weighings"],["Rapport de valorisation","Rendements et rejets.","sorting"],["État des stocks","Disponibilités et seuils.","stock"],["Rapport financier","Recettes, dépenses et solde.","finance"],["Rapport de sécurité","Incidents et actions correctives.","incidents"]];$("#workspace").innerHTML=`<section class="report-grid">${cards.map(c=>`<article class="report-card"><h3>${c[0]}</h3><p>${c[1]}</p><button class="btn btn-light btn-small" data-report="${c[2]}">Charger et exporter</button></article>`).join("")}</section>`;}
  async function renderAudit(){setPage("Journal d’audit","Traçabilité serveur des opérations sensibles.");const rows=await api("/api/audit");$("#workspace").innerHTML=`<section class="panel"><div class="panel-head"><div><h2>Historique des actions</h2><p>${rows.length} événements</p></div></div><div>${rows.map(a=>`<div class="audit-row"><strong>${escapeHTML(formatDate(a.created_at))}</strong><span>${escapeHTML(a.user_name)}</span><div><b>${escapeHTML(a.action)} — ${escapeHTML(a.module)}</b><br><span>${escapeHTML(a.details)}</span></div><span>${escapeHTML(a.ip_address||"—")}</span></div>`).join("")}</div></section>`;}
  async function reportExport(module){try{state.rows=await api(`/api/resources/${module}`);exportCSV(module);}catch(error){toast(error.message,"error");}}
  async function loadNotifications(){
    try{const items=await api("/api/notifications");$("#notificationCount").textContent=items.filter(n=>!n.is_read).length;$("#notificationList").innerHTML=items.map(n=>`<article class="notification-item"><strong>${escapeHTML(n.title)}</strong><span>${escapeHTML(n.message)}</span><span>${formatDate(n.created_at)}</span></article>`).join("")||'<p class="muted">Aucune notification.</p>';}catch{}
  }

  document.addEventListener("click",async event=>{
    const open=event.target.closest("[data-open-login]");if(open)openLogin();
    const demo=event.target.closest("[data-demo-login]");if(demo){const [email,password]=demo.dataset.demoLogin.split("|");$("#loginEmail").value=email;$("#loginPassword").value=password;await login(email,password);}
    const nav=event.target.closest("[data-nav]");if(nav&&state.user){event.preventDefault();await navigate(nav.dataset.nav);}
    const add=event.target.closest("[data-add]");if(add)openForm(add.dataset.add);
    const quick=event.target.closest("[data-new]");if(quick)openForm(quick.dataset.new);
    const edit=event.target.closest("[data-edit]");if(edit)openForm(edit.dataset.edit,edit.dataset.id);
    const del=event.target.closest("[data-delete]");if(del)requestDelete(del.dataset.delete,del.dataset.id);
    const exp=event.target.closest("[data-export]");if(exp)exportCSV(exp.dataset.export);
    const report=event.target.closest("[data-report]");if(report)await reportExport(report.dataset.report);
    if(event.target.id==="cancelForm")closeForm();
  });
  $("#loginForm").addEventListener("submit",e=>{e.preventDefault();login($("#loginEmail").value.trim(),$("#loginPassword").value);});
  $("#closeLogin").addEventListener("click",closeLogin);$("#loginOverlay").addEventListener("click",e=>{if(e.target===e.currentTarget)closeLogin()});
  $("#togglePassword").addEventListener("click",()=>$("#loginPassword").type=$("#loginPassword").type==="password"?"text":"password");
  $("#logoutBtn").addEventListener("click",logout);$("#menuBtn").addEventListener("click",()=>$("#sidebar").classList.add("open"));$("#sidebarClose").addEventListener("click",()=>$("#sidebar").classList.remove("open"));
  $("#notificationBtn").addEventListener("click",()=>$("#notificationPanel").classList.add("open"));$("#closeNotifications").addEventListener("click",()=>$("#notificationPanel").classList.remove("open"));
  $("#closeModal").addEventListener("click",closeForm);$("#formOverlay").addEventListener("click",e=>{if(e.target===e.currentTarget)closeForm()});$("#dynamicForm").addEventListener("submit",e=>{e.preventDefault();submitForm(e.currentTarget)});
  $("#cancelConfirm").addEventListener("click",closeConfirm);$("#acceptConfirm").addEventListener("click",()=>state.confirmAction?.());
  $("#workspace").addEventListener("input",e=>{if(e.target.id==="tableSearch")filterTable(e.target.value)});$("#mobileNavToggle").addEventListener("click",()=>$("#publicNav").classList.toggle("open"));
  window.addEventListener("resize",()=>{if(state.currentModule==="dashboard"&&state.dashboard)drawOperationsChart(state.dashboard.chart)});

  restoreSession();
})();
