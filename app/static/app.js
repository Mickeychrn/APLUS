"use strict";

const refreshButton = document.getElementById("refresh");
const refreshLabel = document.getElementById("refresh-label");
const statusRegion = document.getElementById("status-region");
let checking = false;

function updateCard(prefix, state, badge, value, detail) {
  const badgeElement = document.getElementById(`${prefix}-badge`);
  badgeElement.className = `badge ${state}`;
  badgeElement.textContent = badge;
  document.getElementById(`${prefix}-value`).textContent = value;
  document.getElementById(`${prefix}-detail`).textContent = detail;
}

async function requestStatus(path) {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 12000);
  try {
    const response = await fetch(path, {
      signal: controller.signal,
      cache: "no-store",
      headers: { Accept: "application/json" },
    });
    const data = await response.json();
    if (!response.ok || data.status !== "ok") {
      throw new Error(data.detail || "服务暂时不可用，请稍后重试");
    }
    return data;
  } catch (error) {
    if (error.name === "AbortError") throw new Error("检查超时，请检查服务或数据库网络连接");
    if (error instanceof TypeError || error instanceof SyntaxError) {
      throw new Error("无法连接服务，请检查网络后重试");
    }
    throw error;
  } finally {
    clearTimeout(timeout);
  }
}

async function checkApi() {
  try {
    await requestStatus("/health");
    updateCard("api", "ok", "运行正常", "服务在线", "FastAPI 服务响应正常，可接收请求");
  } catch (error) {
    updateCard("api", "error", "检查失败", "服务不可用", error.message);
  }
}

async function checkDatabase() {
  try {
    const data = await requestStatus("/health/db");
    updateCard("db", "ok", "连接正常", "已连接", `当前数据库：${data.database}`);
    document.getElementById("db-version").textContent = data.server_version;
  } catch (error) {
    updateCard("db", "error", "需要检查", "未连接", error.message);
    document.getElementById("db-version").textContent = "—";
  }
}

async function refreshStatus() {
  if (checking) return;
  checking = true;
  refreshButton.disabled = true;
  refreshLabel.textContent = "正在检查";
  statusRegion.setAttribute("aria-busy", "true");
  updateCard("api", "pending", "检查中", "正在检测…", "检查 FastAPI 服务是否正常响应");
  updateCard("db", "pending", "检查中", "正在连接…", "验证数据库连接与可用性");
  document.getElementById("db-version").textContent = "—";
  try {
    await Promise.allSettled([checkApi(), checkDatabase()]);
    document.getElementById("checked-at").textContent = `最近检查 ${new Date().toLocaleTimeString("zh-CN", { hour12: false })}`;
  } finally {
    checking = false;
    refreshButton.disabled = false;
    refreshLabel.textContent = "刷新状态";
    statusRegion.setAttribute("aria-busy", "false");
  }
}

refreshButton.addEventListener("click", refreshStatus);
refreshStatus();
