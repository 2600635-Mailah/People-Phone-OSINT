# Phone Number OSINT Tool

## 1. Setup (one time)
```bash
python -m venv venv
venv\Scripts\activate          # Windows  (Linux/Mac: source venv/bin/activate)
pip install -r requirements.txt
```
`.env` file ko `osint_phone.py` wale folder mein hi rakhna hai.

**PhoneInfoga (optional):** https://github.com/sundowndev/phoneinfoga/releases se apne OS ka binary download karo.
`phoneinfoga.exe` ko isi folder mein rakh do (ya PATH mein add kar do).

## 2. Run
```bash
python osint_phone.py "+923001234567" --analyst "Your Name"
python osint_phone.py "03001234567" --region PK
python osint_phone.py "+923001234567" --skip serpapi intelx   # quota bachane ke liye
```

## 3. Output
`report_<number>_<time>/` folder ban jata hai:
- `report.html`: full report. Browser mein open karo aur Ctrl+P se PDF save kar lo.
- `raw_evidence.json`: har tool ka raw response (evidence ke liye)

## 4. Manual steps (report ke liye)
1. Report ke section 7 mein WhatsApp/Telegram links khol kar screenshots lo.
2. Section 7 table ka "Result" column fill karo.
3. Section 9 "Analyst Conclusion" khud likho.

## Free quota note
NumVerify, APILayer aur NumLookupAPI ki limit 100 requests/month hai, aur IPQS ki ~35/day.
Isi liye tool ko bar bar mat chalao. Ek run se hi poora data aa jata hai.
