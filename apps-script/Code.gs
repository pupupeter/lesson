/**
 * 選車紀錄 — Google Apps Script Web App
 *
 * 呼叫時自動在「選車紀錄」工作表新增一列：
 *   A 欄：日期時間（伺服器當下時間）
 *   B 欄：車款編號（1–4）
 *
 * 用法：
 *   POST  <Web App URL>   body: car=3   （網頁按鈕使用）
 *   GET   <Web App URL>?car=3           （瀏覽器直接測試用）
 *   GET   <Web App URL>                 讀取最新一筆：{"ok":true,"count":5,"time":"2026/12/03 11:17:11","car":1}
 */

const SPREADSHEET_ID = '15MbWEMdVYDZJsGTo0DbWttUEmsMBxAoJvdxY8NOnGn0';
const SHEET_NAME = '選車紀錄';

function doPost(e) {
  return save_(e);
}

function doGet(e) {
  // 沒有 car 參數 → 回傳最新一筆紀錄（給 Blockly 用 JSON 讀取）
  if (!(e && e.parameter && e.parameter.car)) return latest_();
  return save_(e);
}

function latest_() {
  const sheet = SpreadsheetApp.openById(SPREADSHEET_ID).getSheetByName(SHEET_NAME);
  const row = sheet.getLastRow();
  if (row < 2) return json_({ ok: true, count: 0, time: '', car: 0 });
  const values = sheet.getRange(row, 1, 1, 2).getValues()[0];
  const time = Utilities.formatDate(new Date(values[0]), 'Asia/Taipei', 'yyyy/MM/dd HH:mm:ss');
  return json_({ ok: true, count: row - 1, time: time, car: Number(values[1]) });
}

function save_(e) {
  const car = Number(e && e.parameter && e.parameter.car);
  if (!Number.isInteger(car) || car < 1 || car > 4) {
    return json_({ ok: false, error: '車款編號必須是 1-4' });
  }

  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const sheet = SpreadsheetApp.openById(SPREADSHEET_ID).getSheetByName(SHEET_NAME);
    sheet.appendRow([new Date(), car]);
    sheet.getRange(sheet.getLastRow(), 1).setNumberFormat('yyyy/MM/dd HH:mm:ss');
  } finally {
    lock.releaseLock();
  }
  return json_({ ok: true, car: car });
}

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}
