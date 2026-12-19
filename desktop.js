"use strict";
const fields = {
  speed:["目标速度 · 米/秒",3.3], dt:["更新间隔 · 秒",0.2],
  speed_variation:["配速浮动 · 秒/公里",15], route_deviation:["路线偏移 · 度",0.000025],
  route_segments:["偏移分段数",5], tunnel_timeout:["隧道超时 · 秒",30],
  host:["RSD 地址",""], port:["RSD 端口",""],
  manual:["手动隧道",false], debug:["调试日志",false], dark:["深色界面",false]
};
const values = {};
for (const [key,[title,def]] of Object.entries(fields)) {
  const label = document.createElement("label"), input = document.createElement("input");
  label.textContent = title + " ";
  input.id = key;
  input.type = typeof def === "boolean" ? "checkbox" : typeof def === "number" ? "number" : "text";
  input.step = "any";
  label.append(input);
  el("options").append(label);
  values[key] = def;
}
function showSettings() {
  document.body.classList.toggle("dark",values.dark);
  el("params").textContent = (values.manual ? "手动隧道" : "USB 用户态隧道") + " · " +
    values.speed + " m/s · 每 " + values.dt + " 秒更新";
  for (const key in fields) el(key)[el(key).type==="checkbox"?"checked":"value"] = values[key];
}
function data() {
  return points.map(p => online ? {...p,crs:"WGS84"} : p);
}
function display(route) {
  if (!route?.length) return;
  chooseMode(true);
  field.value = route.map(p=>p.lng.toFixed(7)+","+p.lat.toFixed(7)).join("\n");
  render();
  el("fit").click();
}
function bind(id, fn) {
  el(id).onclick = async () => {
    el("notice").textContent = "";
    try { await fn(); }
    catch(e) { el("notice").textContent = e.message || String(e); }
  };
}
async function setup() {
  const api = window.pywebview.api;
  const checks = el("checks");
  let checking = false, busy = false;
  async function inspect() {
    if (checking) return;
    checking = true;
    el("report").textContent = "正在检查…";
    el("again").disabled = true;
    try {
      const result = await api.detect();
      el("report").replaceChildren();
      for (const [key,row] of Object.entries(result)) {
        const line = document.createElement("p");
        line.textContent = (row.ok===null?"— ":row.ok?"✓ ":"✕ ") + key + "　" + row.detail;
        el("report").append(line);
      }
      el("driver").hidden = result["USB 通信"].ok === true;
      el("device").textContent = !result["USB 通信"].ok ? "驱动或服务异常" :
        !result["设备数量"].ok ? "请连接一台设备" : !result["配对与信任"].ok ? "待信任" :
        !result["开发者模式"].ok ? "请检查开发者模式" :
        result["开发者镜像"].ok ? "USB 已就绪" : "请检查镜像";
      return result;
    } catch(e) {
      el("device").textContent = "检测未完成";
      el("report").textContent = e.message || "检测超时，请解锁手机后重试";
    } finally { checking = false; el("again").disabled = false; }
  }
  bind("detect",()=>{checks.showModal(); return inspect();});
  bind("again",inspect);
  bind("driver",()=>api.install_driver());
  bind("recover",()=>api.start("recover",values,[]));
  bind("logs",()=>el("history").showModal());
  bind("prefs",()=>{showSettings();el("settings").showModal();});
  bind("cancel",()=>el("settings").close());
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
      el("settings").close();
    } catch(e) {el("settingError").textContent = e.message;}
  });
  bind("open",async()=>display(await api.open_route(false)));
  bind("example",async()=>display(await api.open_route(true)));
  bind("yaml",async()=>{
    const result = await api.import_config();
    if (result) {
      Object.assign(values,result.config);
      showSettings();
      display(result.points);
    }
  });
  bind("save",async()=>{if(await api.save_route(data())) el("notice").textContent="已保存路线";});
  bind("clear",()=>{ if(confirm("清空当前路线？")) {field.value="";render();} });
  bind("mount",()=>api.start("mount",values,[]));
  bind("go",async()=>{
    if(el("save").disabled) throw Error("请先绘制或导入有效路线");
    if(!values.manual) {
      const rows = await inspect();
      if(!rows || Object.entries(rows).some(([k,r])=>k!=="管理员权限" && r.ok!==true)) {
        checks.showModal();
        return;
      }
    }
    if (el("save").disabled) throw Error("路线已变更，请重新检查");
    await api.start("run",values,data());
  });
  bind("stop",()=>api.stop());
  async function update() {
    try {
      const state = await api.status();
      const finished = busy && !state.busy;
      busy = state.busy;
      el("state").textContent = state.state;
      el("recovery").hidden = busy || !state.recovery;
      el("transfer").hidden = !state.progress;
      if(state.progress) {
        const {phase,done,total} = state.progress;
        el("phase").textContent = phase;
        if(total) {
          el("bar").max = total;
          el("bar").value = done;
        } else el("bar").removeAttribute("value");
        const mb = n => (n/1048576).toFixed(2);
        el("bytes").textContent = total ? "下载 "+Math.floor(done*100/total)+"% · "+mb(done)+" / "+mb(total)+" MiB" : "";
      }
      el("stop").textContent = busy && state.action==="mount" ? "取消挂载" : "停止并恢复";
      if(finished) inspect();
      el("lines").textContent = state.lines.join("\n");
      el("last").textContent = state.lines.at(-1) || "";
      el("stop").disabled = !state.busy;
      for(const id of ["go","mount","prefs","open","yaml","example","online","offline","clear","undo","points","web","local"]) {
        el(id).inert = state.busy;
      }
    } finally {setTimeout(update,600);}
  }
  update();
  setTimeout(enableTiles, 0);
  try {Object.assign(values,await api.preferences());}
  catch(e) {el("notice").textContent=e.message;}
  showSettings();
  const first = await inspect();
  if(first && first["USB 通信"].ok===false && !checks.open) checks.showModal();
  async function monitor() {
    try {
      if(!checking && await api.usb_changed()) await inspect();
    } finally { setTimeout(monitor,2500); }
  }
  monitor();
}
if(window.pywebview?.api) setup();
else window.addEventListener("pywebviewready",setup,{once:true});
