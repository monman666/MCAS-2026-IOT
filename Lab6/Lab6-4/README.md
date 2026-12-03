# Lab6-4 進階實驗

學號：N98151059

## 實驗目的

將原本使用 Google Gemini API 的 Flask 聊天網站，改為透過 Groq API 串接 OpenAI GPT-OSS-120B 模型。

## 實作內容

- 使用 Groq Python SDK 串接 AI 模型。
- 使用 openai/gpt-oss-120b 模型。
- 保留 Flask 登入及登出功能。
- 使用伺服器端對話紀錄保存對話上下文。
- 修改前端介面名稱為 GPT-OSS-120B Chat。
- 使用 Port 3001 獨立運行進階題網站。
- API Key 透過 .env 環境變數管理，不上傳至 GitHub。

## 執行方式

於 Lab6 根目錄的 .env 設定 GROQ_API_KEY 與 GROQ_MODEL，安裝 requirements.txt 所列套件後，執行 python app.py。

## 實驗成果

成功透過 Flask 網頁與 GPT-OSS-120B 模型進行對話，完成替換 AI 模型之進階實驗。
