# 3B Mini Game Physics & Loop Engine

Bu proje, Python (**FastAPI**) tabanlı gerçek zamanlı bir oyun döngüsü ve fizik motoru ile **Three.js** destekli üç boyutlu web arayüzünü tek bir sunucu mimarisinde birleştiren bir yazılım tasarım kalıpları projesidir. Sistem, oyun döngüsünü, fizik/çarpışma adımlarını, komut akışını, veri uyarlamalarını ve varlık durumlarını backend tarafında yönetirken; **WebSocket** ve **REST API** aracılığıyla tarayıcıdaki 3B arayüzü anlık olarak senkronize eder.

---

## 🎯 Projenin Amacı ve Çalışma Mantığı

Projenin temel amacı, oyun mekaniklerini (döngü kontrolü, oyuncu hareket ve saldırı durumları, düşman üretimi, sahne hiyerarşisi, olay takibi, komut yürütme ve veri/arayüz uyarlama) modüler, okunabilir ve genişletilebilir bir yapıda kurgulamaktır.

- **Backend (`FastAPI` & `Uvicorn`):** Oyun motorunu (`GameEngine`), fizik güncellemelerini, `backend/app/patterns/` altındaki tasarım kalıbı bileşenlerini ve çift yönlü WebSocket iletişimini yönetir. Aynı zamanda `frontend/` klasöründeki statik arayüz dosyalarını sunarak tüm sistemi tek port (`8000`) üzerinden çalıştırır.
- **Frontend (`Three.js`, HTML, CSS, JavaScript):** Backend'den gelen anlık durum verilerini (`snapshot`) işleyerek 3B sahneyi, karakter ve düşman modellerini, saldırı görsellerini, canlı sahne ağacını (`Composite Sahne Ağacı`) ve olay günlüğünü (`Observer & Olay Günlüğü`) gerçek zamanlı olarak günceller.

---

## 🧩 Kullanılan Tasarım Kalıpları (Design Patterns) ve Görevleri

Projede `backend/app/patterns/` paketi altında aşağıdaki tasarım kalıpları modüler olarak uygulanmıştır; her birinin amacı ve projedeki işlevi aşağıda detaylandırılmıştır:

### 1. Command Pattern (Komut Kalıbı)
- **Ne İşe Yarar?** Bir isteği veya işlemi (örneğin hareket ya da zıplama/aksiyon komutunu) bağımsız bir nesne olarak kapsüller; komutu isteyen katman ile komutu çalıştıran motoru birbirinden ayırır.
- **Projede Nasıl Kullanılır?** `CommandInvoker` ve komut sınıfları (`GameCommand`, `MoveCommand`, `JumpCommand`), oyuncu veya istemci girdilerini doğrudan motor metotlarına sert bağlı olmadan işleyerek yürütür.

### 2. Adapter Pattern (Adaptör / Uyarlayıcı Kalıbı)
- **Ne İşe Yarar?** Arayüzü veya veri biçimi uyumsuz olan iki bileşenin birbiriyle çalışabilmesi için araya bir çevirici/uyarlayıcı katman koyar; mevcut sınıfların yapısını bozmadan uyumluluk sağlar.
- **Projede Nasıl Kullanılır?** `WebSocketInputAdapter` ve `StateSnapshotAdapter`, dışarıdan gelen WebSocket/istemci girdilerini ve motorun iç durum verilerini (`snapshot`) hedef katmanların beklediği biçime uyarlar.

### 3. Factory Method (Fabrika Metodu Kalıbı)
- **Ne İşe Yarar?** Nesne üretim mantığını doğrudan çağıran koddan (oyun döngüsü veya API/UI tetikleyicileri) ayırır; yeni bir nesne tipi eklendiğinde mevcut döngü kodunu değiştirmeden üretim fabrikaları üzerinden üretilmesini sağlar.
- **Projede Nasıl Kullanılır?** Arayüzdeki düşman ekleme kontrolleri (`+ Goblin`, `+ Boss`) üzerinden gelen isteklerde ilgili fabrika seçilen düşmanı kendi `HP`, boyut ve davranış özellikleriyle oluşturup sahneye ekler.

### 4. State Pattern (Durum Kalıbı)
- **Ne İşe Yarar?** Bir nesnenin iç durumu değiştiğinde davranışını değiştirmesini sağlar; bunu uzun ve karmaşık `if/else` blokları yerine ayrı durum sınıflarıyla yönetir.
- **Projede Nasıl Kullanılır?** Oyuncunun bekleme, hareket veya saldırı gibi durumları değiştiğinde hareket kabiliyeti, saldırı etkisi, görsel geri bildirimler ve durum bilgisi ilgili durum sınıfı üzerinden yönetilir.

### 5. Observer Pattern (Gözlemci Kalıbı)
- **Ne İşe Yarar?** Bir nesnede önemli bir olay gerçekleştiğinde, ona bağlı gözlemcilerin otomatik olarak bilgilendirilmesini sağlar; böylece olay üreten motor ile olayları tüketen bileşenler birbirine sıkı bağlı kalmaz.
- **Projede Nasıl Kullanılır?** Döngünün başlatılması/duraklatılması, hasar alınması veya düşman üretilmesi gibi olaylarda olay günlüğü (`Observer & Olay Günlüğü`) ve arayüz bileşenleri eşzamanlı olarak güncellenir.

### 6. Composite Pattern (Bileşik Kalıp)
- **Ne İşe Yarar?** Bireysel nesneleri ve nesne gruplarını aynı temel arayüz altında toplayarak ağaç hiyerarşisinde tek tip işlem yapılmasını sağlar.
- **Projede Nasıl Kullanılır?** Ana sahne, oyuncu, düşman grupları ve bireysel düşman düğümleri hiyerarşik bir ağaç yapısında tutulur ve arayüzdeki **Composite Sahne Ağacı** panelinde canlı olarak gösterilir.

---

## 📄 Tasarım Kalıpları Genişletme Raporu (1 Sayfa)

**Başlık:** Mini Fizik ve Oyun Döngüsü Motorunun (`mini-game`) **Command** ve **Adapter** Tasarım Kalıplarıyla Genişletilmesi

#### 1. Eklenecek Özellikler
Proje, eğitmen notundaki listeden seçilen iki tasarım kalıbı (**Command** ve **Adapter**) ile genişletilmiştir:
- **Command Kalıbı (`GameCommand`, `MoveCommand`, `JumpCommand`, `CommandInvoker`):** Oyuncu hareket veya aksiyon isteklerini (örneğin hareket ve zıplama komutları) bağımsız komut nesneleri olarak kapsüller ve `CommandInvoker` üzerinden yürütür. Böylece girdi/kontrol katmanı ile oyun motorunun iç metotları birbirinden ayrılır.
- **Adapter Kalıbı (`WebSocketInputAdapter`, `StateSnapshotAdapter`):** Dışarıdan gelen istemci/WebSocket girdi verilerini ve oyun motorunun ürettiği durum görüntüsünü (`snapshot`) hedef katmanların beklediği biçime dönüştürür; mevcut sınıf yapıları bozulmadan veri ve arayüz uyumu sağlanır.

#### 2. Bu Kalıpların Seçilme Nedenleri
Gerçek zamanlı oyun döngüsünde istemci girdileri ile sunucu/motor durum akışı farklı biçimlerde ve zamanlamalarda gelir. **Command** kalıbı, kullanıcı ve kontrol işlemlerini standart nesnelere dönüştürerek komut yürütmeyi esnek ve yönetilebilir hale getirir. **Adapter** kalıbı ise WebSocket mesajları ile motor durum yapıları arasındaki format/arayüz uyumsuzluklarını temiz bir uyarlayıcı katmanında çözerek kod tekrarını ve doğrudan bağımlılığı azaltır.

#### 3. Benzer / Karıştırılabilir Kalıplardan Farkları
- **Command ile Strategy Arasındaki Fark:** *Command*, yürütülecek bir isteği veya işlemi ("ne yapılacağını") nesne olarak kapsüller; *Strategy* ise bir işin nasıl hesaplanacağını belirleyen değiştirilebilir bir algoritmayı ("hangi yöntemle yapılacağını") temsil eder.
- **Command ile Method Call / Callback Arasındaki Fark:** Doğrudan metot çağrısı veya basit callback yerine *Command*, işlemi parametreleri ve bağlamıyla birlikte ayrı bir nesne olarak taşır, sıraya alma veya merkezi yürütücü (`Invoker`) üzerinden tetikleme imkânı sunar.
- **Adapter ile Facade Arasındaki Fark:** *Adapter*, uyumsuz iki arayüz veya veri biçimini birbirine uyumlu hale getirmek için çeviri yapar; *Facade* ise karmaşık bir alt sisteme veya birden fazla işleme tek ve sade bir giriş noktası sunar.
- **Adapter ile Decorator Arasındaki Fark:** *Decorator*, mevcut bir nesneye arayüzünü koruyarak yeni davranışlar ekler; *Adapter* ise nesnenin davranışını süslemekten ziyade arayüzünü veya veri formatını başka bir tarafın beklediği şekle dönüştürür.

#### 4. GitHub Güncellemeleri ve Teslim Süreci
Yapılan kod ve dokümantasyon değişiklikleri GitHub deposunun `main` dalına aktarılır; son gönderim tarihinden bir hafta sonrasına kadar olan süre (`25.12.2026`) dikkate alınarak repoda **en az 2 farklı günde** `commit` bulunması sağlanır.

---

## 📂 Proje Klasör Yapısı

```text
mini-game-physics-engine/
├── backend/
│   ├── app/
│   │   ├── patterns/        # Command, Adapter, Factory, State, Observer ve Composite modülleri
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