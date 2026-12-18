# 臺灣漁業資料分析平台

課堂 Streamlit 網頁作業。內建 demo.csv 是模擬數據，正式報告請換成實際資料。

部署：https://share.streamlit.io/ 登入，Create app，選擇此 repository、main、app.py → Deploy。

官方公開資料：https://data.gov.tw/dataset/135844 。網頁支援該資料集欄位 field001 至 field011（選擇單一洋區），或使用包含「年份、魚種、漁獲量」三欄的 CSV（公噸）。使用正式資料前請核對統計口徑及單位。範例年份是西元，G81 若為民國年則保留原年份。

本機執行：pip install -r requirements.txt；streamlit run app.py。
