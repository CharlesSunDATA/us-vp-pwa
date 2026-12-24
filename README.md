# 美股量能支撐（GitHub Pages + iPhone PWA 部署包）

這是一個可免費部署在 **GitHub Pages**、並加入 **iPhone 主畫面** 像原生 App 一樣全螢幕開啟的「美股量能分布（Volume Profile）＋支撐壓力分析工具」。

搭配內建的 **GitHub Actions**，每天美股收盤後會自動抓取最新 180 日日線 OHLCV 並更新到 `data/quotes.json`，手機打開就能秒讀真實數據，完全免費、免架後端伺服器。

---

## 包含檔案清單

- `index.html`：深色手機優先主程式（含 PWA 設定、Service Worker 註冊、即時切換渲染、事件委派、防競態更新）
- `manifest.json`：PWA 應用程式設定檔（名稱「美股量能支撐」、`standalone` 全螢幕模式）
- `sw.js`：離線快取與 `data/quotes.json` 網路優先（Network-First）更新邏輯
- `icon.svg`、`icon-192.png`、`icon-512.png`：深色金色 K 線／量能柱 App 圖示
- `scripts/fetch_quotes.py`：純 Python 標準函式庫抓取 Yahoo Finance 180 日日線（免安裝第三方套件）
- `.github/workflows/update-quotes.yml`：每日自動更新排程＋一鍵手動執行
- `data/quotes.json`：每日收盤後自動更新的真實股價資料庫（初始為空結構，跑完第一次 Action 即填入真實資料）

---

## 新手 5 分鐘部署步驟

### 步驟 1：建立 GitHub 儲存庫並上傳檔案

1. 登入 [GitHub](https://github.com)，點右上角 `+` → **New repository**。
2. 名稱輸入例如 `us-vp-pwa`，選擇 **Public**（免費帳號必須選 Public 才能開 GitHub Pages），按 **Create repository**。
3. 解壓縮本部署包，將裡面**所有檔案與資料夾**（包含隱藏資料夾 `.github/`）上傳至 repo 根目錄：
   - 若使用電腦終端機：
     ```bash
     git init
     git add .
     git commit -m "feat: initial PWA deploy"
     git branch -M main
     git remote add origin https://github.com/你的帳號/us-vp-pwa.git
     git push -u origin main
     ```
   - 若使用網頁版上傳，請記得確認 `.github/workflows/update-quotes.yml` 路徑有正確建立（GitHub 網頁有時不會自動選到隱藏資料夾 `.github`，可用 **Add file → Create new file** 直接貼上檔名 `.github/workflows/update-quotes.yml` 與內容）。

### 步驟 2：開啟 GitHub Pages

1. 進入該 repo 的 **Settings** → 左側選單 **Pages**。
2. 在 **Build and deployment → Source** 選 **Deploy from a branch**。
3. Branch 選擇 **`main`**、資料夾選擇 **`/ (root)`**，按 **Save**。
4. 等待約 1～2 分鐘重新整理，上方會出現你的專屬網址：
   `https://你的帳號.github.io/us-vp-pwa/`

### 步驟 3：手動執行第一次自動更新（填入真實股價）

1. 點選 repo 上方的 **Actions** 分頁。
2. 左側點選 **Update US Stock Quotes**。
3. 右側按 **Run workflow → Run workflow**。
4. 等待約 30 秒看到綠色勾勾，代表 `data/quotes.json` 已更新成 Yahoo Finance 最新 180 日日線。之後每個美股交易日收盤後（約阿德雷德時間週二至週六上午 08:30）都會自動執行。

### 步驟 4：加到 iPhone 主畫面變成「偽原生 App」

1. 用 iPhone **Safari** 開啟 `https://你的帳號.github.io/us-vp-pwa/`。
2. 點擊底部工具列的 **分享按鈕**（方框向上箭頭）。
3. 往下滑點選 **「加入主畫面」**（Add to Home Screen）。
4. 名稱會自動顯示為 **「美股量能支撐」** 並帶入金色量能柱圖示，按右上角 **「新增」**。
5. 回到桌面點開圖示，就是沒有網址列的深色全螢幕 App！

---

## 常見問題

- **為什麼剛部署完顯示「示範資料快取」？**
  因為第一次還沒執行 GitHub Action。完成「步驟 3」後回到 App 按「重新整理」，狀態就會變成 **「每日自動更新」**。
- **想新增或修改預設追蹤的股票怎麼辦？**
  同時編輯 `scripts/fetch_quotes.py` 的 `DEFAULT_TICKERS` 與 `index.html` 的 `CATEGORIES`，push 上去後再手動跑一次 Action 即可。清單外的股票也可以直接在 App 搜尋欄查詢（會自動保存在手機瀏覽器的「搜尋追蹤」）。
- **某檔股票偶爾沒更新怎麼辦？**
  腳本內建單檔容錯，失敗時會保留前次快取且不中斷整批更新；你也可以隨時用 App 內的「匯入 CSV」功能載入 Yahoo Finance 下載的日線檔。
