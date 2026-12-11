"""Uzun ömür profili: satmak için değil, 10-15 yıl binmek için araç seçimi.

Ölçüt: az arıza, ucuz ve kolay bulunan parça, her ustanın bildiği basit mekanik, riskli şanzıman yok.
Puan = seri tabanı (marka/model dayanıklılığı) + yaş/km ayarı + yakıt/vites ayarı. None = bu profile uymaz.
"""

# Seri tabanı (0-100): Japon atmosferik benzinliler en üstte; Kore; sonra parçası ucuz, mekaniği basit yerli/Avrupa.
# Listede olmayan seri profile alınmaz (ör. Chevrolet: marka Türkiye'den çekildi; premium: bakım pahalı;
# küçük hatchback'ler: "kullanışlı" ölçütüne uymaz).
SERI_PUANI = {
    ("Toyota", "Corolla"): 95, ("Toyota", "Auris"): 92, ("Toyota", "RAV4"): 90, ("Toyota", "Verso"): 86,
    ("Toyota", "Yaris"): 80,
    ("Honda", "Civic"): 92, ("Honda", "CR-V"): 88, ("Honda", "City"): 84, ("Honda", "Jazz"): 80,
    ("Mazda", "3"): 88, ("Mazda", "6"): 86, ("Mazda", "CX-5"): 88,
    ("Mitsubishi", "ASX"): 86, ("Mitsubishi", "Lancer"): 84, ("Mitsubishi", "Outlander"): 82,
    ("Suzuki", "SX4 S-Cross"): 84, ("Suzuki", "Vitara"): 84, ("Suzuki", "SX4"): 80,
    ("Hyundai", "Elantra"): 86, ("Hyundai", "Accent Blue"): 84, ("Hyundai", "i30"): 82, ("Hyundai", "ix35"): 80,
    ("Hyundai", "Tucson"): 80, ("Hyundai", "i20"): 76, ("Hyundai", "Accent Era"): 74,
    ("Kia", "Cerato"): 82, ("Kia", "Ceed"): 80, ("Kia", "Sportage"): 78, ("Kia", "Rio"): 74,
    ("Fiat", "Egea"): 76, ("Dacia", "Duster"): 72, ("Opel", "Astra"): 70, ("Skoda", "Octavia"): 70,
    ("Ford", "Focus"): 68, ("Nissan", "Qashqai"): 68, ("Renault", "Fluence"): 66, ("Volkswagen", "Jetta"): 66,
    ("Volkswagen", "Golf"): 66, ("Renault", "Megane"): 64, ("Peugeot", "301"): 62, ("Citroen", "C-Elysée"): 62,
}

# Ön eleme listesinde seri başına en fazla ilan (tercih sırası): dayanıklı Japon/Kore sedan ve SUV'lerin hepsi alınır,
# Egea gibi bol ve yeni olanlar sınırlı, küçük hatchback ve Fransız sedanlar az.
SERI_TAVAN = {"Egea": 45, "Accent Blue": 25, "Astra": 15, "i20": 10, "Accent Era": 5, "Rio": 4, "Fluence": 5,
              "Megane": 3, "Focus": 5, "301": 3, "C-Elysée": 3, "Duster": 6, "Qashqai": 5, "Octavia": 5, "Jetta": 3,
              "Golf": 3}
SERI_TAVAN_VARSAYILAN = 99

# Bu markalarda "Otomatik" çoğunlukla riskli şanzıman demek: DSG/Powershift/EDC/EAT-ETG/DCT/X-tronic CVT.
RISKLI_OTOMATIK = {"Ford", "Volkswagen", "Skoda", "Seat", "Audi", "Renault", "Dacia", "Peugeot", "Citroen", "Fiat",
                   "Nissan"}

NEDEN = {
    "seri": "uzun ömür listesinde değil",
    "yari": "yarı otomatik (otomatikleştirilmiş ya da kuru çift kavrama şanzıman)",
    "otomatik": "bu markada otomatik = riskli şanzıman (DSG/Powershift/EDC/DCT/CVT)",
    "dct": "2016 sonrası Hyundai/Kia dizel otomatik: 7 ileri DCT",
    "yas": "yaşı ya da km'si 10-15 yıl daha kullanmaya uygun değil",
    "motor": "uzun ömürde sorunlu küçük turbo benzinli (1.0 EcoBoost/GTDi)",
}


def omur_puani(r):
    """(puan, neden): puan None ise profile uymaz, neden kısa açıklamadır."""
    taban = SERI_PUANI.get((r.get("marka"), r.get("seri")))
    if taban is None:
        return None, NEDEN["seri"]
    vites, yakit, yil, km = r.get("vites"), r.get("yakit"), r.get("yil") or 0, r.get("km") or 0
    model = r.get("model") or ""
    if r.get("marka") == "Ford" and ("GTDi" in model or "EcoBoost" in model or model.startswith("1.0")):
        return None, NEDEN["motor"]
    if vites == "Yarı Otomatik":
        return None, NEDEN["yari"]
    if vites == "Otomatik" and r.get("marka") in RISKLI_OTOMATIK:
        return None, NEDEN["otomatik"]
    if vites == "Otomatik" and r.get("marka") in ("Hyundai", "Kia") and yakit == "Dizel" and yil >= 2016:
        return None, NEDEN["dct"]
    if yil < (2010 if taban >= 90 else 2011) or km > (230_000 if taban >= 90 else 210_000):
        return None, NEDEN["yas"]
    p = taban + (yil - 2014) * 1.5 - max(0, km - 120_000) / 10_000 * 1.2
    if yakit == "Dizel" and km > 180_000:
        p -= 4                      # enjektör, çift kütleli volan, DPF masrafı yaklaşıyor
    if yakit == "LPG & benzin":
        p -= 3                      # sonradan LPG: sübap/ayar bakımı ister
    if vites == "Otomatik":
        p += 3                      # güvenilir tipte otomatik (tork konvertörlü / Toyota-Honda CVT): baba için konfor
    return round(p, 1), ""
