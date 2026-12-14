# 3B Mini Game Physics & Loop Engine

Bu proje, Python (**FastAPI**) tabanlı gerçek zamanlı bir oyun döngüsü ve fizik motoru ile **Three.js** destekli üç boyutlu web arayüzünü tek bir sunucu mimarisinde birleştiren bir yazılım tasarım kalıpları projesidir. Sistem, oyun döngüsünü, fizik/çarpışma adımlarını ve varlık durumlarını backend tarafında yönetirken; **WebSocket** ve **REST API** aracılığıyla tarayıcıdaki 3B arayüzü anlık olarak senkronize eder.

---

## 🎯 Projenin Amacı ve Çalışma Mantığı

Projenin temel amacı, oyun mekaniklerini (döngü kontrolü, oyuncu hareket ve saldırı durumları, düşman üretimi, sahne hiyerarşisi ve olay takibi) modüler, okunabilir ve genişletilebilir bir yapıda kurgulamaktır.

* **Backend (`FastAPI` & `Uvicorn`):** Oyun motorunu (`GameEngine`), fizik güncellemelerini ve çift yönlü WebSocket iletişimini yönetir. Aynı zamanda `frontend/` klasöründeki arayüz dosyalarını sunarak tüm sistemi tek port (`8000`) üzerinden çalıştırır.
* **Frontend (`Three.js`, HTML, CSS, JavaScript):** Backend'den gelen anlık durum verilerini (`snapshot`) işleyerek 3B sahneyi, karakter ve düşman modellerini, saldırı görsellerini, canlı sahne ağacını ve olay günlüğünü gerçek zamanlı olarak günceller.

---

## 🧩 Kullanılan Tasarım Kalıpları (Design Patterns)

Projede tasarım kalıpları prensipleri doğrultusunda dört temel kalıp `backend/app/patterns/` altında modüler olarak uygulanmıştır:

### 1. Factory Method (Fabrika Kalıbı)
* **Ne İşe Yarar?** Farklı özelliklere, boyutlara ve can değerlerine (`HP`) sahip düşman birimlerinin (`Goblin` ve `Boss`) oluşturulma sürecini ana oyun döngüsünden ve arayüz tetikleyicilerinden ayırır.
* **Projede Nasıl Kullanılır?** Arayüzdeki düşman ekleme kontrolleri (`+ Goblin`, `+ Boss`) üzerinden gelen isteklerle ilgili düşman türü kendi özellikleriyle üretilir ve sahneye eklenir. Yeni bir düşman tipi eklendiğinde çekirdek döngü kodunun değiştirilmesi gerekmez.

### 2. State Pattern (Durum Kalıbı)
* **Ne İşe Yarar?** Oyuncunun oyun içindeki farklı hallerini karmaşık koşul blokları yerine ayrı durum sınıflarıyla yönetir.
* **Projede Nasıl Kullanılır?** Oyuncunun bekleme, hareket ve saldırı gibi durumları aktif hale geldikçe hareket davranışı, saldırı etkisi, kılıç/saldırı halkası görselleştirmesi ve durum bilgisi anlık olarak değişir.

### 3. Observer Pattern (Gözlemci Kalıbı)
* **Ne İşe Yarar?** Oyun motoru içinde oluşan olayların, motoru doğrudan değiştirmeden ilgili dinleyicilere ve arayüz panellerine aktarılmasını sağlar.
* **Projede Nasıl Kullanılır?** Döngünün başlatılması/duraklatılması, hasar alma veya düşman oluşturma gibi olaylar gerçekleştiğinde olay günlüğü (`Observer & Olay Günlüğü`), özet verileri ve ses ipuçları eşzamanlı olarak güncellenir.

### 4. Composite Pattern (Bileşik Kalıp)
* **Ne İşe Yarar?** Sahnedeki tekil nesneleri ve nesne gruplarını ağaç hiyerarşisinde aynı mantıkla yönetmeyi sağlar.
* **Projede Nasıl Kullanılır?** Ana sahne (`ArenaScene`), oyuncu (`Hero`), düşman grupları (`Wave Squad`) ve bireysel düşman düğümleri (`Leaf`) hiyerarşik bir ağaç yapısında tutulur ve arayüzdeki **Composite Sahne Ağacı** panelinde canlı olarak görüntülenir.

---

## 📂 Proje Klasör Yapısı

```text
mini-game-physics-engine/
├── backend/
│   ├── app/
│   │   ├── patterns/        # Factory, State, Observer ve Composite modülleri
│   │   ├── __init__.py
│   │   ├── main.py          # FastAPI uygulaması, WebSocket bağlantısı ve statik dosya sunumu
│   │   ├── engine.py        # GameEngine oyun döngüsü ve fizik hesaplamaları
│   │   └── models.py        # Girdi ve üretim veri modelleri
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js               # Three.js 3B sahne ve WebSocket istemcisi
├── .gitignore
└── README.md# 3B Mini Game Physics & Loop Engine

Bu proje, Python (**FastAPI**) tabanlı gerçek zamanlı bir oyun döngüsü ve fizik motoru ile **Three.js** destekli üç boyutlu web arayüzünü tek bir sunucu mimarisinde birleştiren bir yazılım tasarım kalıpları projesidir. Sistem, oyun döngüsünü, fizik/çarpışma adımlarını ve varlık durumlarını backend tarafında yönetirken; **WebSocket** ve **REST API** aracılığıyla tarayıcıdaki 3B arayüzü anlık olarak senkronize eder.

---

## 🎯 Projenin Amacı ve Çalışma Mantığı

Projenin temel amacı, oyun mekaniklerini (döngü kontrolü, oyuncu hareket ve saldırı durumları, düşman üretimi, sahne hiyerarşisi ve olay takibi) modüler, okunabilir ve genişletilebilir bir yapıda kurgulamaktır.

* **Backend (`FastAPI` & `Uvicorn`):** Oyun motorunu (`GameEngine`), fizik güncellemelerini ve çift yönlü WebSocket iletişimini yönetir. Aynı zamanda `frontend/` klasöründeki arayüz dosyalarını sunarak tüm sistemi tek port (`8000`) üzerinden çalıştırır.
* **Frontend (`Three.js`, HTML, CSS, JavaScript):** Backend'den gelen anlık durum verilerini (`snapshot`) işleyerek 3B sahneyi, karakter ve düşman modellerini, saldırı görsellerini, canlı sahne ağacını ve olay günlüğünü gerçek zamanlı olarak günceller.

---

## 🧩 Kullanılan Tasarım Kalıpları (Design Patterns)

Projede tasarım kalıpları prensipleri doğrultusunda dört temel kalıp `backend/app/patterns/` altında modüler olarak uygulanmıştır:

### 1. Factory Method (Fabrika Kalıbı)
* **Ne İşe Yarar?** Farklı özelliklere, boyutlara ve can değerlerine (`HP`) sahip düşman birimlerinin (`Goblin` ve `Boss`) oluşturulma sürecini ana oyun döngüsünden ve arayüz tetikleyicilerinden ayırır.
* **Projede Nasıl Kullanılır?** Arayüzdeki düşman ekleme kontrolleri (`+ Goblin`, `+ Boss`) üzerinden gelen isteklerle ilgili düşman türü kendi özellikleriyle üretilir ve sahneye eklenir. Yeni bir düşman tipi eklendiğinde çekirdek döngü kodunun değiştirilmesi gerekmez.

### 2. State Pattern (Durum Kalıbı)
* **Ne İşe Yarar?** Oyuncunun oyun içindeki farklı hallerini karmaşık koşul blokları yerine ayrı durum sınıflarıyla yönetir.
* **Projede Nasıl Kullanılır?** Oyuncunun bekleme, hareket ve saldırı gibi durumları aktif hale geldikçe hareket davranışı, saldırı etkisi, kılıç/saldırı halkası görselleştirmesi ve durum bilgisi anlık olarak değişir.

### 3. Observer Pattern (Gözlemci Kalıbı)
* **Ne İşe Yarar?** Oyun motoru içinde oluşan olayların, motoru doğrudan değiştirmeden ilgili dinleyicilere ve arayüz panellerine aktarılmasını sağlar.
* **Projede Nasıl Kullanılır?** Döngünün başlatılması/duraklatılması, hasar alma veya düşman oluşturma gibi olaylar gerçekleştiğinde olay günlüğü (`Observer & Olay Günlüğü`), özet verileri ve ses ipuçları eşzamanlı olarak güncellenir.

### 4. Composite Pattern (Bileşik Kalıp)
* **Ne İşe Yarar?** Sahnedeki tekil nesneleri ve nesne gruplarını ağaç hiyerarşisinde aynı mantıkla yönetmeyi sağlar.
* **Projede Nasıl Kullanılır?** Ana sahne (`ArenaScene`), oyuncu (`Hero`), düşman grupları (`Wave Squad`) ve bireysel düşman düğümleri (`Leaf`) hiyerarşik bir ağaç yapısında tutulur ve arayüzdeki **Composite Sahne Ağacı** panelinde canlı olarak görüntülenir.

---

## 📂 Proje Klasör Yapısı

```text
mini-game-physics-engine/
├── backend/
│   ├── app/
│   │   ├── patterns/        # Factory, State, Observer ve Composite modülleri
│   │   ├── __init__.py
│   │   ├── main.py          # FastAPI uygulaması, WebSocket bağlantısı ve statik dosya sunumu
│   │   ├── engine.py        # GameEngine oyun döngüsü ve fizik hesaplamaları
│   │   └── models.py        # Girdi ve üretim veri modelleri
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js               # Three.js 3B sahne ve WebSocket istemcisi
├── .gitignore
└── README.md