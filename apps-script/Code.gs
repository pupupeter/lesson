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
 */

const SPREADSHEET_ID = '15MbWEMdVYDZJsGTo0DbWttUEmsMBxAoJvdxY8NOnGn0';
const SHEET_NAME = '選車紀錄';

function doPost(e) {
  return save_(e);
}

function doGet(e) {
  return save_(e);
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
