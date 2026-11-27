# JH Studio 內容與 Pages CMS 使用說明

## 檔案用途

| 檔案 | 用途 |
| --- | --- |
| `index.html` | 網站版面與 JavaScript；載入 JSON 後才產生作品、服務、音樂與合作夥伴畫面。 |
| `projects.json` | 網站共用內容：Hero、About 與聯絡方式。 |
| `data/works.json` | 全部作品資料，也是 Pages CMS 的「作品」表單資料來源。 |
| `data/craft.json` | Craft 服務項目。 |
| `data/music.json` | Spotify、YouTube、SoundCloud 的嵌入設定。 |
| `data/partners.json` | 合作夥伴跑馬燈名單。 |
| `images/` | 由 Pages CMS 新上傳的圖片存放位置。既有圖片仍在 `assets/`，所以目前畫面不會改變。 |
| `.pages.yml` | Pages CMS 的後台表單與圖片上傳規則。 |

## 日後手動新增作品

開啟 `data/works.json`，在陣列最後新增一個物件；可直接複製下列範本：

```json
{
  "id": "2026-new-work",
  "title": "作品名稱",
  "category": "Music",
  "cover_image": "images/your-cover.jpg",
  "year": "2026 / 11",
  "summary": "一句簡短介紹。",
  "content": "作品的完整介紹。",
  "link": "https://example.com",
  "sort_order": 90,
  "visible": true,
  "role": "Live Sound Engineering",
  "badge": "Music Production",
  "featured": false
}
```

`category` 只能填 `Music` 或 `Objects`。`sort_order` 愈小，網站愈前面；`visible: false` 可先隱藏作品而不刪除。圖片放到 `images/` 後，`cover_image` 使用 `images/檔名.jpg`；不需要在 `index.html` 新增卡片。

## 第一次啟用 Pages CMS

1. 先把這次新增的 `data/`、`images/`、`.pages.yml` 與網站程式推送到 GitHub 的預設分支（通常是 `main`）。請確認 GitHub Pages 已經從同一個分支部署。
2. 前往 [Pages CMS](https://app.pagescms.org)，選擇 **Sign in with GitHub**，並完成 GitHub 授權。
3. 第一次使用時，GitHub 會要求安裝 **Pages CMS GitHub App**。選擇你的帳號，並授權 `jh800624/jhstudio` 這個 repository（或授權所有 repositories）。
4. 回到 Pages CMS，打開 `jh800624/jhstudio`。它會自動讀取 repository 根目錄的 `.pages.yml`；左側應該出現「作品」。
5. 打開「作品」即可用表單新增、編輯或刪除項目。封面圖欄位選擇上傳後，圖片會提交到 `images/`，並自動把路徑寫入 `cover_image`。
6. 要調整網站顯示順序，編輯每個作品的「排序」數字：數字小的排在前面。建議保留間距，例如 10、20、30，未來新增作品可填 15、25，不必重排全部作品。
7. 設定「顯示於網站」為關閉可暫時下架作品。按 Pages CMS 的儲存按鈕後，系統會直接建立 Git commit；GitHub Pages 部署完成後，網站就會更新。

## 小提醒

- 新作品的圖片請從 Pages CMS 上傳，不要手動把二進位檔貼進 JSON。
- 目前舊作品使用 `assets/` 裡的既有圖片，這是為了完全保留原網站畫面；新圖會統一進 `images/`。
- 若後台沒有立刻出現設定，重新整理 repository 頁面；確認 `.pages.yml` 位於 repository 根目錄且已經推送。
