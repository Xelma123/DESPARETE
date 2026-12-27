"""AOMDV mesaj biçimleri ve sabitleri.

Kaynak sırası (`v2/02` §R4.1):

  1. Makale: M. K. Marina, S. R. Das, "On-demand Multipath Distance Vector
     Routing in Ad Hoc Networks", IEEE ICNP 2001
     (`protokol_kaynaklari/marina_das_2001_aomdv_icnp.pdf`).
  2. Makalenin değiştirmediği her şey RFC 3561; sabitler `aodv_bicim.py`den
     gelir.
  3. İkisinde de olmayan seçimler `aomdv.py`nin başlığında beyan edilir.
     ns-2.35'in (Caleffi 2008) seçimleri alınmadı.

RREQ'e `ilk_atlama` alanı eklenir (makale §3.2: "Each RREQ now carries an
additional field called firsthop"). Genişliği makalede yoktur; düğüm adresi
taşıdığı için 32 bit seçildi. RREQ 25 bayttan 29 bayta çıkar.

RREP ve RERR AODV'ninkiyle aynıdır. RREP'in `atlama` alanı AOMDV'de ilan edilen
atlama sayısını taşır (§3.1).
"""

from __future__ import annotations

from sim2.gozlem.kontrol import MesajBicimi
from protokoller.aodv_bicim import RREQ as _AODV_RREQ

__all__ = ["RREQ", "K_CEVAP"]

# AODV'nin RREQ alanları ve `ilk_atlama`. Kontrol düzlemi biçimleri adıyla
# saydığı için ad "RREQ" kalır.
RREQ = MesajBicimi("RREQ", _AODV_RREQ.alanlar + (("ilk_atlama", 32),))

# Makale §3.2: hedef, farklı komşulardan gelen RREQ kopyalarının en çok k
# tanesini yanıtlar; deneylerde k = 3 (`protokol_kaynaklari/README.md`).
K_CEVAP: int = 3
