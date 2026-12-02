const $ = (s) => document.querySelector(s);
const money = n => "₹" + Number(n).toLocaleString("en-IN", {maximumFractionDigits:2});
const toast = msg => { const t=$("#toast"); t.textContent=msg; t.classList.add("show"); setTimeout(()=>t.classList.remove("show"),2300); };
async function api(url, options={}) {
  const res = await fetch(url, {headers:{"Content-Type":"application/json"}, ...options});
  const data = await res.json();
  if(!res.ok) throw new Error(data.error || "Something went wrong");
  return data;
}
function showView(name){
  document.querySelectorAll(".view").forEach(v=>v.classList.remove("active"));
  document.querySelectorAll(".nav-link").forEach(v=>v.classList.toggle("active",v.dataset.view===name));
  $("#"+name+"-view").classList.add("active");
  const titles={overview:"Your campus, in one place.",attendance:"Attendance that keeps you on track.",assignments:"Make progress, one task at a time.",expenses:"Your money, made clearer.",events:"Find your campus moment."};
  $("#page-title").textContent=titles[name];
  if(name==="attendance") loadAttendance();
  if(name==="assignments") loadAssignments();
  if(name==="expenses") loadExpenses();
}
document.querySelectorAll(".nav-link").forEach(b=>b.addEventListener("click",()=>showView(b.dataset.view)));
document.querySelectorAll("[data-go]").forEach(b=>b.addEventListener("click",()=>showView(b.dataset.go)));

async function loadDashboard(){
  const d=await api("/api/dashboard");
  $("#stat-attendance").innerHTML=d.attendance+'<small>%</small>';
  $("#attendance-progress").style.width=Math.min(d.attendance,100)+"%";
  $("#stat-pending").textContent=d.pending;
  $("#stat-expenses").textContent=money(d.expenses);
  $("#event-preview").innerHTML=d.events.map(e=>`<div class="event-row"><div class="date-box">${e.date.split(" ")[1]}<small>${e.date.split(" ")[0].toUpperCase()}</small></div><div><b>${e.name}</b><small>Campus event</small></div><span class="event-tag">${e.tag}</span></div>`).join("");
  const a=await api("/api/attendance");
  $("#attendance-chart").innerHTML=a.map(x=>{let p=x.conducted?Math.round(x.attended*100/x.conducted):0;return `<div class="bar-row"><span>${x.subject}</span><div class="bar-track"><div class="bar-fill" style="width:${p}%"></div></div><span class="bar-value">${p}%</span></div>`}).join("");
  $("#all-events").innerHTML=d.events.map(e=>`<article class="event-card"><div class="date-box">${e.date.split(" ")[1]}<small>${e.date.split(" ")[0].toUpperCase()}</small></div><h3>${e.name}</h3><p>${e.tag} · College campus</p></article>`).join("");
}
async function loadAttendance(){
  const rows=await api("/api/attendance");
  $("#attendance-list").innerHTML=rows.map(x=>{let p=x.conducted?((x.attended/x.conducted)*100).toFixed(1):0;return `<div class="data-row"><div class="row-icon">▦</div><div class="row-main"><b>${x.subject}</b><small>${x.attended} attended out of ${x.conducted} classes</small></div><div class="row-meta"><strong>${p}%</strong>attendance</div></div>`}).join("");
}
async function loadAssignments(){
  const rows=await api("/api/assignments");
  $("#assignment-list").innerHTML=rows.map(x=>`<div class="data-row"><div class="row-icon">${x.completed?"✓":"☷"}</div><div class="row-main"><b>${x.title}</b><small>${x.subject} · Due ${x.due_date}</small></div><button class="completion-btn ${x.completed?"done":""}" data-task="${x.id}">${x.completed?"Completed":"Mark done"}</button></div>`).join("");
  document.querySelectorAll("[data-task]").forEach(b=>b.addEventListener("click",async()=>{await api("/api/assignments/"+b.dataset.task,{method:"PATCH"});loadAssignments();loadDashboard();toast("Assignment status updated");}));
}
async function loadExpenses(){
  const rows=await api("/api/expenses");
  $("#expense-list").innerHTML=rows.map(x=>`<div class="data-row"><div class="row-icon">${x.category==="Food"?"◉":x.category==="Travel"?"↗":x.category==="Study"?"▤":"₹"}</div><div class="row-main"><b>${x.title}</b><small>${x.category} · ${x.spent_on}</small></div><div class="row-meta"><strong>${money(x.amount)}</strong></div></div>`).join("");
}
$("#attendance-form").addEventListener("submit",async e=>{e.preventDefault();const f=new FormData(e.target);try{await api("/api/attendance",{method:"POST",body:JSON.stringify({subject:f.get("subject"),attended:f.get("attended"),conducted:f.get("conducted")})});e.target.reset();await loadAttendance();await loadDashboard();toast("Attendance saved");}catch(err){toast(err.message)}});
$("#assignment-form").addEventListener("submit",async e=>{e.preventDefault();const f=new FormData(e.target);try{await api("/api/assignments",{method:"POST",body:JSON.stringify(Object.fromEntries(f))});e.target.reset();await loadAssignments();await loadDashboard();toast("Assignment added");}catch(err){toast(err.message)}});
$("#expense-form").addEventListener("submit",async e=>{e.preventDefault();const f=new FormData(e.target);try{await api("/api/expenses",{method:"POST",body:JSON.stringify(Object.fromEntries(f))});e.target.reset();await loadExpenses();await loadDashboard();toast("Expense added");}catch(err){toast(err.message)}});
loadDashboard().catch(e=>toast(e.message));
