# Where the data of this course come from

Every file is UTF-8 text with Unix line ends. `sha256sum -c SHA256SUMS`, run in this folder, tells whether the copies are
complete.

| File | What it is | Source | Terms |
|:--|:--|:--|:--|
| `stray_birds.txt` | the 326 verses of *Stray Birds* (1916) by Rabindranath Tagore; on each line the number, a tab, the verse | Project Gutenberg, text no. 6524 | in the public domain (first published 1916; the author died in 1941) |
| `gitanjali.txt` | the 103 songs of *Gitanjali (Song Offerings)* (1912) by Rabindranath Tagore, in the author's English prose; one paragraph on each line, an empty line between songs | Project Gutenberg, text no. 7164 | in the public domain (first published 1912) |
| `weather_2022.csv` | lowest and highest temperature (°C) and rain (mm) of each day of 2022 at a station in Anantapur, Bengaluru, Chennai, Jodhpur, New Delhi and Thiruvananthapuram | Global Historical Climatology Network - Daily (GHCN-Daily), Version 3, NOAA National Centers for Environmental Information, https://doi.org/10.7289/V5D21VHZ | open data; please cite the source |
| `iris.csv` | sepal and petal length and width (cm) of 150 iris flowers, 50 of each of three species | R. A. Fisher, "The use of multiple measurements in taxonomic problems", *Annals of Eugenics* 7 (1936), 179-188; the copy in scikit-learn 1.7.2 | free to use |
| `digits.csv` | 1,797 pictures of handwritten digits; on each line 64 grey values from 0 to 16 (8 rows of 8, from the top left), then the digit | E. Alpaydin and C. Kaynak, "Optical Recognition of Handwritten Digits", UCI Machine Learning Repository (1998), https://doi.org/10.24432/C50P49; the test part, as copied in scikit-learn 1.7.2 | CC BY 4.0 |
| `training_log.txt` | the log of 20 epochs of training of a small classifier on `digits.csv` | made for this course; the numbers are those of a real run | free to use |

## What was changed

- **The two books.** The header and the licence text of Project Gutenberg were removed, the marks of italics taken out, the
  lines of each verse or paragraph joined, and the double hyphens written as dashes. The words were not changed. In verses 12
  and 93 of *Stray Birds* a closing quotation mark is missing; it is missing in the source too.
- **The weather.** Values that carry a quality flag of GHCN-Daily were left out. Nothing else was corrected or filled in, so
  many fields are **empty**: the station sent no value for that day. An empty field of `rain` does not mean "no rain"; it
  means that nothing was reported. The stations are IN001020700 (Anantapur), IN009010100 (Bengaluru), IN020040900 (Chennai),
  IN019180500 (Jodhpur), IN022021900 (New Delhi) and IN010100400 (Thiruvananthapuram).
- **The flowers.** The column names were shortened. The copy of this table in the UCI repository has errors in two flowers;
  this one has Fisher's values.
- **The digits.** The grey values are written as whole numbers.

M. J. Menne, I. Durre, R. S. Vose, B. E. Gleason and T. G. Houston, "An overview of the Global Historical Climatology
Network-Daily database", *Journal of Atmospheric and Oceanic Technology* 29 (2012), 897-910, describes the weather data.
