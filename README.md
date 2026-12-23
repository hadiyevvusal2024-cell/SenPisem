# SenPisem

Bu bizim Python layihəmizdir (ShopScout). Proqram iki saytdan məhsulları yığır: books.toscrape.com və dummyjson.com.

## Necə işə salmaq olar

Python 3.11 və ya yuxarı lazımdır.

```
py -m pip install -r requirements.txt
py main.py
```

## Saytları yormamaq üçün

Proqram robots.txt-yə baxır, sorğular arasında 1 saniyə gözləyir və xəta olanda 3 dəfə yenidən cəhd edir. Cavablar keşdə qalır.

## Kim nə edib

- Vüsal (komanda rəhbəri): menyu, config, storage, birləşdirmə
- Toğrul: HTTP sorğuları, robots.txt, keş
- Günel: kitab scraper-i
- Zeynəb: API və giriş
- Suad: təmizləmə, dəyişikliklər, hesabat, ixrac, testlər

## Git

Hər kəs öz branch-ində işləyir, sonra Pull Request ilə develop-a birləşdirilir. Sonda develop main-ə keçir.