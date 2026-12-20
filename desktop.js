"use strict";
const fields = {
  speed:["目标速度 · 米/秒",3.3], dt:["更新间隔 · 秒",0.2],
  speed_variation:["配速浮动 · 秒/公里",15], route_deviation:["路线偏移 · 度",0.000025],
  route_segments:["偏移分段数",5], tunnel_timeout:["隧道超时 · 秒",30],
  manual:["手动隧道",false], host:["RSD 地址",""], port:["RSD 端口",""]
};
const values = {};
for (const [key,[title,def]] of Object.entries(fields)) {
  const label = document.createElement("label"), input = document.createElement("input");
  label.textContent = title + " ";
  input.id = key;
  input.type = typeof def === "boolean" ? "checkbox" : typeof def === "number" ? "number" : "text";
  input.step = "any";
  if (key === "manual") {
    label.id = "manualField";
    label.prepend(input, " ");
  } else label.append(input);
  el("options").append(label);
  values[key] = def;
}
bindLabels(el("options"));
setLanguage(language);
function syncTunnel() {
  el("host").disabled = el("port").disabled = !el("manual").checked;
}
el("manual").onchange = syncTunnel;
function showSettings() {
  message(el("connection"),values.manual ? "手动 RSD" : "USB");
  el("velocity").textContent = values.speed + " m/s";
  el("interval").textContent = values.dt + " s";
  for (const key in fields) el(key)[el(key).type==="checkbox"?"checked":"value"] = values[key];
  syncTunnel();
}
showSettings();
function data() {
  return points.map(p => online ? {...p,crs:"WGS84"} : p);
}
function checkIcon(ok) {
  const icon = document.createElementNS("http://www.w3.org/2000/svg","svg");
  icon.setAttribute("viewBox","0 0 24 24");
  icon.setAttribute("role","img");
  icon.setAttribute("aria-label",translate(ok===null ? "未确认" : ok ? "通过" : "未通过"));
  icon.classList.add(ok===null ? "unknown" : ok ? "pass" : "fail");
  const path = ok===null ? "M8 12h8" : ok ? "M7 12l3.3 3.3L17 8.7" : "M9 9l6 6m0-6l-6 6";
  icon.innerHTML = '<circle cx="12" cy="12" r="11" fill="currentColor" opacity=".14"/>' +
    '<path d="'+path+'" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>';
  return icon;
}
function display(route) {
  if (!route?.length) return;
  chooseMode(true);
  field.value = route.map(p=>p.lng.toFixed(7)+","+p.lat.toFixed(7)).join("\n");
  render();
  el("fit").click();
}
function showFailure(title, error) {
  message(el("failureTitle"),title);
  message(el("failureDetail"),error?.message || String(error));
  el("failure").returnValue = "";
  if (!el("failure").open) el("failure").showModal();
}
el("failure").onclose = () => {
  if (el("failure").returnValue === "logs") {
    showPage("logs");
    el("lines").scrollTop = el("lines").scrollHeight;
  }
};
function bind(id, fn) {
  el(id).onclick = async () => {
    message(el("notice"),"");
    try { await fn(); }
    catch(e) { showFailure("操作失败",e); }
  };
}
async function setup() {
  const api = window.pywebview.api;
  if (api.system_language) {
    try { setLanguage(await api.system_language()); }
    catch { /* Keep the browser locale if Windows cannot report a display language. */ }
  }
  const terms = el("disclaimer");
  terms.oncancel = event => event.preventDefault();
  el("quit").onclick = () => api.quit();
  await new Promise(resolve => {
    terms.onclose = resolve;
    terms.showModal();
  });
  el("options").oninput = () => { message(el("settingError"),""); };
  let checking = false, busy = false;
  let lastReport;
  function drawReport() {
    if (!lastReport) return;
    messages.delete(el("report"));
    el("report").replaceChildren();
    for (const [key,row] of Object.entries(lastReport)) {
      const line = document.createElement("p");
      const name = document.createElement("strong");
      name.textContent = translate(key);
      const detail = document.createElement("span");
      detail.textContent = translate(row.detail);
      line.append(checkIcon(row.ok),name,detail);
      el("report").append(line);
    }
  }
  async function inspect() {
    if (checking) return;
    checking = true;
    lastReport = null;
    message(el("report"),"正在检查…");
    el("developer").disabled = el("again").disabled = true;
    try {
      const result = await api.detect();
      lastReport = result;
      drawReport();
      el("driver").hidden = result["USB 通信"].ok === true;
      message(el("device"),!result["USB 通信"].ok ? "驱动或服务异常" :
        !result["设备数量"].ok ? "请连接一台设备" : !result["配对与信任"].ok ? "待信任" :
        result["系统版本"]?.ok === false ? "系统版本不支持" :
        !result["开发者模式"].ok ? "请检查开发者模式" :
        result["开发者镜像"].ok ? "USB 已就绪" : "请检查镜像");
      el("device").classList.toggle("ready",messages.get(el("device")) === "USB 已就绪");
      return result;
    } catch(e) {
      el("device").classList.remove("ready");
      message(el("device"),"检测未完成");
      message(el("report"),e.message || "检测超时，请解锁手机后重试");
    } finally { el("device").title = el("device").textContent; checking = false; el("developer").disabled = el("again").disabled = false; }
  }
  bind("detect",()=>{showPage("detect"); return inspect();});
  bind("again",inspect);
  bind("developer",async()=>{
    if (busy || checking) return;
    if (!confirm(translate("开启开发者模式会降低设备安全性，可能立即重启 iPhone 并中断热点。请保存工作，解锁并只连接一台 iPhone。继续吗？"))) return;
    await api.start("developer",{},[]);
  });
  bind("driver",()=>api.install_driver());
  let holding = false;
  bind("resetLocation",async()=>{
    if (holding) return api.release_location();
    if (confirm(translate("将停止当前 USB 设备的模拟定位。请只连接需要恢复的 iPhone，继续吗？"))) {
      await api.start("reset",{},[]);
    }
  });
  bind("recover",()=>api.start("recover",values,[]));
  bind("cancel",()=>{showSettings(); message(el("settingError"),"");});
  bind("apply",async()=>{
    const next = {};
    for (const key in fields) {
      const input = el(key);
      next[key] = input.type==="checkbox" ? input.checked : input.type==="number" ? Number(input.value) : input.value;
    }
    try {
      await api.save_preferences(next);
      Object.assign(values,next);
      showSettings();
      message(el("settingError"),"设置已保存");
    } catch(e) {message(el("settingError"),e.message);}
  });
  const list = el("routeList"), search = el("routeSearch");
  let loadedText = "", loadedName = "", names = [], matches = [], active = -1;
  const sources = api.route_sources ? await api.route_sources() : {};
  const label = routeLabel;
  document.addEventListener("languagechange", () => {
    drawReport();
    el("device").title = el("device").textContent;
    if (list.hidden) closeList();
    else filterRoutes(search.value);
  });
  function closeList() {
    list.hidden = true;
    search.setAttribute("aria-expanded","false");
    search.removeAttribute("aria-activedescendant");
    search.value = label(loadedName);
  }
  function highlight(index) {
    if (!matches.length) return;
    list.children[active]?.setAttribute("aria-selected","false");
    active = (index + matches.length) % matches.length;
    const option = list.children[active];
    option.setAttribute("aria-selected","true");
    search.setAttribute("aria-activedescendant",option.id);
    option.scrollIntoView({block:"nearest"});
  }
  function filterRoutes(query) {
    const normalize = text => text.normalize("NFKC").toLowerCase();
    const terms = normalize(query).trim().split(/\s+/);
    matches = names.filter(name=>{
      const aliases = name.startsWith("北京大学-") ? " PKU 北大" : "";
      const text = normalize(name.slice(0,-4) + " " + (routeNames[name] || "") + aliases);
      return terms.every(term=>text.includes(term));
    });
    list.replaceChildren();
    active = -1;
    matches.forEach((name,index)=>{
      const item = document.createElement("div");
      item.id = "routeOption" + index;
      item.setAttribute("role","option");
      item.textContent = label(name);
      if (sources[name]) {
        const badge = document.createElement("span");
        badge.textContent = translate(sources[name]);
        item.append(badge);
      }
      item.onclick = () => selectRoute(name);
      list.append(item);
    });
    if (!matches.length) {
      const empty = document.createElement("div");
      empty.className = "empty";
      empty.textContent = translate(names.length ? "未找到匹配路线" : "路线目录为空");
      list.append(empty);
    }
    list.hidden = false;
    list.scrollTop = 0;
    search.setAttribute("aria-expanded","true");
    search.removeAttribute("aria-activedescendant");
    if (query.trim()) highlight(0);
  }
  list.onmousedown = e => e.preventDefault();
  search.onfocus = () => { search.value = ""; filterRoutes(""); };
  search.onclick = () => { if (list.hidden) { search.select(); filterRoutes(""); } };
  search.oninput = () => filterRoutes(search.value);
  search.onblur = closeList;
  search.onkeydown = e => {
    if (e.isComposing || e.keyCode === 229) return;
    if (e.key === "Escape") { e.preventDefault(); search.blur(); }
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault();
      if (list.hidden) filterRoutes("");
      highlight(e.key === "ArrowDown" ? active+1 : active < 0 ? matches.length-1 : active-1);
    }
    if (e.key === "Enter" && !list.hidden && matches.length) {
      e.preventDefault();
      selectRoute(matches[Math.max(0,active)]);
    }
  };
  async function refreshRoutes() {
    names = await api.list_routes();
    if (!names.includes(loadedName)) loadedName = "";
    if (list.hidden) closeList();
    else filterRoutes(search.value);
  }
  bind("refresh",refreshRoutes);
  bind("routeFolder",()=>api.show_routes());
  refreshRoutes().catch(e=>showFailure("读取路线目录失败",e));
  async function selectRoute(name) {
    search.blur();
    search.disabled = true;
    message(el("notice"),"");
    try {
      const route = await api.open_route(name);
      const draft = online ? field.value : drafts.online;
      if (draft.trim() && draft !== loadedText && !confirm(translate("当前地图有未保存的修改，确定切换路线？"))) {
        return;
      }
      display(route);
      loadedName = name;
      loadedText = field.value;
    } catch(e) {
      showFailure("载入路线失败",e);
    } finally { search.disabled = false; closeList(); }
  }
  bind("save",async()=>{
    const snapshot = field.value, wasMap = online;
    const saved = await api.save_route(data());
    if (!saved) return;
    if (wasMap) {
      loadedText = snapshot;
      loadedName = typeof saved === "string" ? saved : "";
    }
    message(el("notice"),"已保存路线");
    await refreshRoutes();
  });
  bind("clear",()=>{
    if (!confirm(translate("清空当前路线？"))) return;
    if (online) {
      search.value = "";
      loadedName = loadedText = "";
    }
    field.value = "";
    render();
  });
  bind("mount",()=>api.start("mount",values,[]));
  const target = el("lapTarget");
  let previousStats, previousResult;
  function drawRun(stats) {
    const goal = stats?.target ?? target.valueAsNumber;
    const lap = stats?.lap || 0, fraction = stats?.fraction || 0;
    const progress = lap && goal ? (lap - 1 + fraction) / goal : fraction;
    const seconds = Math.floor(stats?.elapsed || 0);
    el("runTime").textContent = [Math.floor(seconds/3600),Math.floor(seconds/60)%60,seconds%60]
      .map(n=>String(n).padStart(2,"0")).join(":");
    el("runLaps").textContent = lap + " / " + (goal === 0 ? "∞" : goal || "—");
    el("runSpeed").textContent = (stats ? stats.speed.toFixed(2) : "—") + " m/s";
    el("runBar").value = progress;
    el("runPercent").textContent = Math.floor(progress*100) + "%";
  }
  target.oninput = ()=>{
    drawRun(null);
    el("runResult").hidden = true;
  };
  bind("go",async()=>{
    if (!target.reportValidity()) return;
    if(el("save").disabled) throw Error("请先绘制或选择有效路线");
    if(!values.manual) {
      const rows = await inspect();
      if(!rows || Object.entries(rows).some(([k,r])=>k!=="管理员权限" && r.ok!==true)) {
        showPage("detect");
        return;
      }
    }
    if (el("save").disabled) throw Error("路线已变更，请重新检查");
    if (!target.reportValidity()) return;
    await api.start("run",{...values,laps:target.valueAsNumber},data());
    drawRun(null);
    el("runPanel").scrollIntoView({block:"nearest"});
  });
  bind("stop",()=>api.stop());
  let failureId;
  async function update() {
    try {
      const state = await api.status();
      const finished = busy && !state.busy;
      busy = state.busy;
      target.disabled = busy;
      holding = !!state.holding;
      el("resetLocation").disabled = busy && !holding;
      const statsKey = JSON.stringify(state.run_stats);
      if (statsKey !== previousStats) {
        previousStats = statsKey;
        drawRun(state.run_stats);
      }
      let result = holding ? "已停在终点，点击「恢复实际定位」结束模拟。" : "";
      if (!busy && !state.failure && !state.recovery && state.state === "已完成") {
        if (state.action === "run" && state.run_stats) result = "目标已完成，已发送恢复指令，请在手机地图核实定位。";
        if (["recover","reset"].includes(state.action)) result = "已发送清除定位指令，请在手机地图核实";
      }
      if (result !== previousResult) {
        previousResult = result;
        el("runResult").hidden = !result;
        message(el("runResult"),result);
      }
      el("state").hidden = !busy;
      message(el("state"),busy ? state.state : "");
      if (!busy && state.failure && state.failure.id !== failureId) {
        failureId = state.failure.id;
        const task = {developer:"开启开发者模式",mount:"挂载镜像",run:"运行",recover:"恢复定位",reset:"恢复定位"}[state.action];
        showFailure((task || "操作") + "失败",state.failure.detail);
      }
      el("recovery").hidden = busy || !state.recovery;
      el("transfer").hidden = !state.progress;
      if(state.progress) {
        const {phase,done,total} = state.progress;
        message(el("phase"),phase);
        if(total) {
          el("bar").max = total;
          el("bar").value = done;
        } else el("bar").removeAttribute("value");
        const mb = n => (n/1048576).toFixed(2);
        message(el("bytes"),total ? "下载 "+Math.floor(done*100/total)+"% · "+mb(done)+" / "+mb(total)+" MiB" : "");
      }
      message(el("stop"),busy && state.action==="mount" ? "取消挂载" : "停止并恢复");
      el("developer").inert = busy;
      message(el("developerResult"),lastReport?.["开发者模式"]?.ok ? "" : state.developer_result || "");
      if(finished) inspect();
      const lines = el("lines"), text = state.lines.map(translate).join("\n");
      if (lines.textContent !== text) {
        const follow = lines.scrollHeight - lines.scrollTop - lines.clientHeight < 32;
        lines.textContent = text;
        if (follow) lines.scrollTop = lines.scrollHeight;
      }
      el("stop").disabled = el("stop").hidden = !state.busy || holding || ["developer","reset","recover"].includes(state.action) || state.state === "清除定位中";
      el("tools").hidden = busy || el("editor").hidden;
      el("settings").inert = busy;
      for(const id of ["go","mount","online","offline","clear","undo","points","web","local"]) {
        el(id).inert = state.busy;
      }
    } finally {setTimeout(update,600);}
  }
  update();
  setTimeout(enableTiles, 0);
  try {Object.assign(values,await api.preferences());}
  catch(e) {showFailure("载入设置失败",e);}
  showSettings();
  const first = await inspect();
  if(first && first["USB 通信"].ok===false && !el("editor").hidden) showPage("detect");
  async function monitor() {
    try {
      if(!checking && await api.usb_changed()) await inspect();
    } finally { setTimeout(monitor,2500); }
  }
  monitor();
}
if(window.pywebview?.api) setup();
else window.addEventListener("pywebviewready",setup,{once:true});
