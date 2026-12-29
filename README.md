# Gas and electricity calculator

Estimates a UK home energy bill from gas and electricity meter readings.

Open `index.html` in a browser: there is nothing to install.

- An illustrated guide (`guide.html`) shows how to read the meters and fill in the calculator. Its pictures are in `images/`.
- Enter meter readings or units used, and the last and current bill dates. The days are counted for you.
- A notice says whether rates are going up or down, when, and what the same usage would cost before and after.
- VAT is shown for each fuel and for the whole bill. Gas is 5%. Electricity is 0% from 1 October 2026 to 30 June 2027, and 5% at other times.
- A side panel shows each formula with your numbers filled in.
- Gas is for metric (m³) meters: m³ × 1.02264 × calorific value ÷ 3.6 = kWh.
- Unit rates and standing charges fill in from EDF's open tariff data by region, tariff, payment method and date. They are locked unless the tariff is set to "I'll type my rates".
- Type the first half of a postcode to find the region. Only that half is sent to EDF. EDF's current tariffs are listed live.
- The page asks EDF for live rates when opened. If it cannot reach EDF, it hides the postcode box and uses the rates saved inside `index.html`.
- To refresh the saved rates, run `python update_rates.py`. EDF's standard rates usually change every three months.
- Both pages link to [EDF's tariff page](https://www.edfenergy.com/gas-and-electricity#our-energy-tariffs).
- Entries are kept only in your own browser.

This is an estimate, not a bill, and is not affiliated with any energy supplier.
