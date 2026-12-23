# Data source

`mena_electricity_2000_2024.csv` is a subset of the **Our World in Data energy dataset**
(https://github.com/owid/energy-data), made by `scripts/get_data.py`: 12 MENA countries, 2000-2024,
electricity generation by source, electricity demand, net imports and population.

- License: Creative Commons Attribution 4.0 (CC BY 4.0), as stated in the dataset's README.
- Original sources named by OWID for these columns: Ember (Yearly Electricity Data) and the Energy
  Institute Statistical Review of World Energy; population from OWID's population dataset.
- Changes made here: rows filtered to 12 countries and 2000-2024; biofuel generation added to
  "other renewables"; blank source values (a country with no generation from that source) set to 0.

Credit line used in the workbook: *Source: Our World in Data, based on Ember and the Energy Institute
Statistical Review of World Energy (CC BY 4.0).*
