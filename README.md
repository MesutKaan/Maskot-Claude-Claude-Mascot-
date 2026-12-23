# Claude Buddy

Claude Code bir yanıtı bitirince ekranın ortasında kocaman zıplayan, 👌 yapan ve
"CODE WRITTEN!" diyen turuncu piksel maskot.

## Kolay kurulum (Windows)

1. Bu sayfada yeşil **Code** → **Download ZIP**.
2. ZIP'e sağ tık → **Tümünü ayıkla**.
3. Klasördeki **KUR.bat** dosyasına çift tıkla.
   "Windows bilgisayarınızı korudu" çıkarsa: **Ek bilgi → Yine de çalıştır**.

Python yoksa kurulmaya çalışılır. Masaüstüne kısayol eklenir ve sonraki
adımları anlatan bir sayfa açılır. Kaldırmak için `KALDIR.bat`.

## Gerekenler

- Windows 10 veya 11
- Python 3.10+ ([python.org](https://www.python.org/downloads/); "tcl/tk" seçili kalsın)
- Ek paket yok, sadece standart kütüphane

## Çalıştırma (VS Code)

1. Zip'i **kalıcı** bir klasöre çıkar (hook bu yolu kullanacak).
2. VS Code → File → Open Folder → `claude-buddy`.
3. Terminalde:

       py run.pyw --settings

   veya Python Debugger eklentisiyle F5.

Terminal hemen geri dönebilir; uygulama arka planda çalışır. Tepsi ikonuna
sol tık ayarları açar, sağ tık menü gösterir (Test / Ayarlar / Çıkış).
İkon görünmüyorsa görev çubuğundaki `^` okuna bak.

## Test

Ayarlar penceresinde **TEST ET**, ya da uygulama açıkken:

    py run.pyw --test

## Claude Code'a bağlama

Ayarlarda **Claude Code'a bağla** düğmesine bas veya:

    py run.pyw --install-hooks

Sonra Claude Code'u yeniden başlat ve `/hooks` ile `Stop` kaydını kontrol et.
`%USERPROFILE%\.claude\settings.json` dosyasına eklenen kayıt (yollar sende
farklı olur):

```json
{
  "hooks": {
    "Stop": [
      { "hooks": [ {
        "type": "command",
        "command": "C:\\Python313\\pythonw.exe",
        "args": ["C:\\araclar\\claude-buddy\\run.pyw", "--hook"],
        "async": true,
        "timeout": 10
      } ] }
    ]
  }
}
```

Diğer ayarların korunur, eski dosya `settings.json.buddy-backup` olarak
yedeklenir. Kaldırmak için: `py run.pyw --uninstall-hooks`.

## claude.ai (Chrome / Edge)

1. Claude Buddy'yi başlat.
2. `chrome://extensions` (Edge: `edge://extensions`) → Geliştirici modu.
3. "Paketlenmemiş öğe yükle" → `browser-extension` klasörünü seç.
4. Açık claude.ai sekmelerini yenile ve bir mesaj gönder.

Eklenti sayfadaki "yanıt yazılıyor" işaretlerine bakar. Bu resmi bir API
değildir; site değişirse `content.js` içindeki `BUSY` satırı güncellenmelidir.

## Exe yapma

`build_exe.bat` dosyasını çalıştır (PyInstaller'ı internetten kurar).
Çıktı: `dist\ClaudeBuddy.exe`. Exe'yi kalıcı bir yere koy, aç ve ayarlardan
"Claude Code'a bağla" ile "Windows ile başlat"ı **yeniden** yap.

## Mimari

    Claude Code (Stop hook) ─► run.pyw --hook ─► POST 127.0.0.1:47821/event
                                                        │
                        tepsi ikonu / test ─────► kuyruk ─► animasyon + ses

| Dosya | Görev |
|---|---|
| `sprites.py`, `animation.py` | piksel çizim ve zaman çizelgesi |
| `audio.py` | 8-bit melodinin üretimi |
| `events.py` | localhost olay dinleyici |
| `hooks.py` | Claude Code bağlantısı |
| `settings.py`, `ui.py`, `autostart.py` | ayarlar |
| `overlay.py`, `tray.py`, `app.py` | Windows penceresi ve birleştirme |

## Başka araç bağlama

Uygulama açıkken `X-Claude-Buddy: 1` başlığıyla POST gönder (PowerShell):

    Invoke-RestMethod http://127.0.0.1:47821/event -Method Post -Headers @{"X-Claude-Buddy"="1"} -Body '{"type":"done","source":"arac","message":"BUILD DONE!"}'

`message` en fazla 15 karakter; A-Z, 0-9, `!`, `?` ve boşluk (Türkçe harf yok).

## Sınırlamalar

- **Claude masaüstü uygulaması algılanmaz.** claude.ai için aşağıdaki eklenti var.
- `Stop`, kod yazılmasa da her yanıtın sonunda tetiklenir.
- Claude Code WSL, SSH veya konteyner içinde çalışıyorsa oradaki `127.0.0.1`
  Windows'a ulaşmayabilir; bu kurulum yerel Windows içindir.
- Uygulama kapalıyken hook sessizce hiçbir şey yapmaz.
- Tam ekran özel modundaki oyunların üstünde görünmeyebilir.
- Animasyon sürerken gelen ikinci olay yok sayılır.

## Sorun giderme

- Hata görmek için: `py -m claude_buddy --settings` (konsolda yazar).
- Hook çalışmıyorsa Claude Code'u güncelle (`args` alanı yeni sürüm ister).
- Projeyi taşırsan hook'u yeniden bağla.

## Geliştirme

    py -m unittest discover -s tests -t .
    py tools/preview.py
