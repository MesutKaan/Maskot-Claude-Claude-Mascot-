# Claude Buddy

Claude bir cevabı bitirince ekranın ortasında beliren piksel maskot. Kod,
mesaj, video, görsel, dosya ve araştırma için ayrı animasyonları vardır.

## Kurulum

Bu sayfada **Code → Download ZIP**, sonra ZIP'i ayıklayın.

| Sistem | Yapılacak |
|---|---|
| Windows | `KUR.bat` dosyasına çift tıklayın (uyarı çıkarsa: Ek bilgi → Yine de çalıştır) |
| macOS | Terminal'de `bash ` yazın, `kur.sh` dosyasını pencereye sürükleyip Enter'a basın |
| Linux | Ayıklanan klasörde `bash kur.sh` |

Ek paket (PySide6) Claude Buddy'ye özel bir ortama otomatik kurulur.
Kurulum sonunda masaüstüne kısayol eklenir ve sonraki adımları anlatan sayfa
açılır. Claude Code kancası, tarayıcı eklentisi ve ayarlar o sayfada anlatılır.

## Destek durumu

| | claude.ai (eklenti) | Claude uygulaması (deneme) |
|---|---|---|
| Windows | denendi | henüz doğrulanmadı |
| macOS | henüz doğrulanmadı | henüz doğrulanmadı |
| Linux | henüz doğrulanmadı | henüz doğrulanmadı (Ubuntu/Debian) |

İş türü ekrandakilerden tahmin edilir ve yanılabilir. Mesaj metni hiçbir
yere gönderilmez; yalnızca iş türü bilgisayarınızdaki uygulamaya iletilir.
Tam ekran uygulamaların üstünde görünmeyebilir. Wayland'da konum değişebilir.

## Geliştirme

    python -m pip install PySide6-Essentials
    python run.pyw --settings
    python -m unittest discover -s tests -t .
