set -eu
mkdir -p W18/privato
cd W18/privato
curl --max-time 50 -LsS 'https://assets.traderepublic.com/assets/files/IT/Instrument_Universe_IT_en.pdf' -o listino.pdf
pdftotext -layout listino.pdf listino.txt
