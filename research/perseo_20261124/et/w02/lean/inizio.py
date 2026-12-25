from pathlib import Path
src=Path('lean206/src/Perseo206.cs').read_text()
s=src.replace('SetStartDate(2020,1,2);','if(tag.EndsWith("Cpost")) SetStartDate(2020,1,2); else SetStartDate(2022,4,1);').replace('prefix+".txt"));','prefix+".txt")).Where(row=>String.CompareOrdinal(row.Substring(0,10),StartDate.ToString("yyyy-MM-dd"))>=0).ToArray();')
Path('lean206/src/Perseo206.cs').write_text(s)
