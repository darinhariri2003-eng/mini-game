# 3B Mini Game Physics & Loop Engine

Bu proje, Python (**FastAPI**) tabanlı gerçek zamanlı bir oyun döngüsü ve fizik motoru ile **Three.js** destekli üç boyutlu web arayüzünü tek bir sunucu mimarisinde birleştiren bir yazılım tasarım kalıpları projesidir. Sistem, oyun döngüsünü, fizik/çarpışma adımlarını, girdi/komut akışını ve varlık durumlarını backend tarafında yönetirken; **WebSocket** ve **REST API** aracılığıyla tarayıcıdaki 3B arayüzü anlık olarak senkronize eder.

---

## 🎯 Projenin Amacı ve Çalışma Mantığı

Projenin temel amacı, oyun mekaniklerini (döngü kontrolü, oyuncu hareket ve saldırı durumları, düşman üretimi, sahne hiyerarşisi, olay takibi, komut yürütme, arayüz/veri uyarlama ve adım yürütme akışı) modüler, okunabilir, test edilebilir ve genişletilebilir bir yapıda kurgulamaktır.

- **Backend (`FastAPI` & `Uvicorn`):** Oyun motorunu (`GameEngine`), fizik ve çarpışma güncellemelerini, `backend/app/patterns/` altındaki tasarım kalıbı bileşenlerini ve çift yönlü WebSocket iletişimini yönetir. Aynı zamanda `frontend/` klasöründeki statik arayüz dosyalarını sunarak tüm sistemi tek port (`8000`) üzerinden çalıştırır.
- **Frontend (`Three.js`, HTML, CSS, JavaScript):** Backend'den gelen anlık durum verilerini (`snapshot`) işleyerek 3B sahneyi, karakter ve düşman modellerini, saldırı görsellerini, canlı sahne ağacını (`Composite Sahne Ağacı`) ve olay günlüğünü (`Observer & Olay Günlüğü`) gerçek zamanlı olarak günceller.

---

## 🧩 Kullanılan Tasarım Kalıpları (Design Patterns) ve Görevleri

Projede `backend/app/patterns/` paketi altında aşağıdaki tasarım kalıpları modüler olarak uygulanmıştır; her birinin amacı ve projedeki işlevi aşağıda detaylandırılmıştır:

### 1. Factory Method (Fabrika Metodu Kalıbı)
- **Ne İşe Yarar?** Nesne üretim mantığını doğrudan çağıran koddan (oyun döngüsü veya API/UI tetikleyicileri) ayırır; yeni bir nesne tipi eklendiğinde mevcut döngü kodunu değiştirmeden üretim fabrikaları üzerinden üretilmesini sağlar.
- **Projede Nasıl Kullanılır?** Arayüzdeki düşman ekleme kontrolleri (`+ Goblin`, `+ Boss`) üzerinden gelen isteklerde ilgili fabrika (`GoblinFactory`, `BossFactory`) seçilen düşmanı kendi `HP`, boyut ve davranış özellikleriyle oluşturup sahneye ekler.

### 2. State Pattern (Durum Kalıbı)
- **Ne İşe Yarar?** Bir nesnenin iç durumu değiştiğinde davranışını değiştirmesini sağlar; bunu uzun ve karmaşık `if/else` blokları yerine ayrı durum sınıflarıyla yönetir.
- **Projede Nasıl Kullanılır?** Oyuncunun bekleme (`Idle`), hareket veya saldırı (`Attacking`) gibi durumları değiştiğinde hareket kabiliyeti, saldırı etkisi, görsel geri bildirimler ve durum bilgisi ilgili durum sınıfı üzerinden yönetilir.

### 3. Observer Pattern (Gözlemci Kalıbı)
- **Ne İşe Yarar?** Bir nesnede (yayıncı/konu) önemli bir olay gerçekleştiğinde, ona bağlı gözlemcilerin otomatik olarak bilgilendirilmesini sağlar; böylece olay üreten motor ile olayları tüketen bileşenler birbirine sıkı bağlı kalmaz.
- **Projede Nasıl Kullanılır?** Döngünün başlatılması/duraklatılması, hasar alınması veya düşman üretilmesi gibi olaylarda olay günlüğü (`Observer & Olay Günlüğü`), durum panelleri ve ses/bildirim dinleyicileri eşzamanlı olarak güncellenir.

### 4. Composite Pattern (Bileşik Kalıp)
- **Ne İşe Yarar?** Bireysel nesneleri (`Leaf`) ve nesne gruplarını (`Composite`) aynı temel arayüz altında toplayarak ağaç hiyerarşisinde tek tip işlem yapılmasını sağlar.
- **Projede Nasıl Kullanılır?** Ana arena sahnesi (`ArenaScene`), oyuncu (`Hero`), düşman grupları (`Wave Squad`) ve tekil düşman birimleri hiyerarşik bir ağaç yapısında tutulur ve arayüzdeki **Composite Sahne Ağacı** panelinde canlı olarak gösterilir.

### 5. Command Pattern (Komut Kalıbı)
- **Ne İşe Yarar?** Bir isteği veya işlemi (örneğin hareket ya da zıplama/aksiyon komutunu) bağımsız bir nesne olarak kapsüller; komutu isteyen katman ile komutu çalıştıran motoru birbirinden ayırır ve komutların sıraya alınmasını, tetiklenmesini veya kaydedilmesini kolaylaştırır.
- **Projede Nasıl Kullanılır?** `CommandInvoker` ve komut sınıfları (`GameCommand`, `MoveCommand`, `JumpCommand`), oyuncu veya istemci girdilerini doğrudan motor metodlarına sert bağlı olmadan işleyerek yürütür.

### 6. Adapter Pattern (Adaptör / Uyarlayıcı Kalıbı)
- **Ne İşe Yarar?** Arayüzü veya veri biçimi uyumsuz olan iki bileşenin birbiriyle çalışabilmesi için araya bir çevirici/uyarlayıcı katman koyar; mevcut sınıfların yapısını bozmadan uyumluluk sağlar.
- **Projede Nasıl Kullanılır?** `WebSocketInputAdapter` ve `StateSnapshotAdapter`, dışarıdan gelen WebSocket/istemci girdilerini ve motorun iç durum verilerini (`snapshot`) hedef katmanların beklediği biçime uyarlar.

### 7. Facade Pattern (Cephe / Basitleştirilmiş Arayüz Kalıbı)
- **Ne İşe Yarar?** Alt sistemdeki birden fazla adımı veya iç çağrıyı tek, sade ve anlaşılır bir arayüz arkasında toplar; dış katmanların iç karmaşıklığa doğrudan bağımlı olmasını engeller.
- **Projede Nasıl Kullanılır?** `GameEngineFacade`, `step_and_snapshot` metodu aracılığıyla simülasyon adımını ilerletme (`step` veya `update`) ve güncel durum görüntüsünü (`snapshot`) alma işlemlerini tek çağrıda birleştirir.

### 8. Template Method Pattern (Şablon Metot Kalıbı)
- **Ne İşe Yarar?** Bir algoritmanın veya işlem akışının genel iskeletini ve adım sırasını üst sınıfta sabitlerken, bazı adımların alt sınıflarca özelleştirilmesine izin verir.
- **Projede Nasıl Kullanılır?** `SimulationStepTemplate` ve `StandardGameTick`, her simülasyon adımında (`run_tick`) `validate_state` $\rightarrow$ `update_physics` $\rightarrow$ `apply_rules` $\rightarrow$ `build_snapshot` sırasını koruyarak tutarlı bir döngü yürütür.

---

## 📄 Tasarım Kalıpları Genişletme Raporu (1 Sayfa)

**Başlık:** Mini Fizik ve Oyun Döngüsü Motorunun (`mini-game`) **Facade** ve **Template Method** Tasarım Kalıplarıyla Genişletilmesi

#### 1. Projeye Eklenecek Özellikler
Projenin `backend/app/patterns/` yapısı kapsamında mevcut simülasyon ve kontrol akışına iki tasarım kalıbı entegre edilmiştir:
- **Facade Kalıbı (`GameEngineFacade`):** Simülasyon adımını çalıştırma (`step` veya `update`) ve güncel durum görüntüsünü (`snapshot`) alma işlemlerini tek ve sade bir arayüzde (`step_and_snapshot`) toplar. Böylece kontrol ve WebSocket katmanları motorun iç ayrıntılarına doğrudan bağlı kalmadan tek bir noktadan işlem yapabilir.
- **Template Method Kalıbı (`SimulationStepTemplate` ve `StandardGameTick`):** Her simülasyon adımının (`run_tick`) çalışma sırasını üst sınıfta sabitler: durum/zaman doğrulama (`validate_state`) $\rightarrow$ fizik güncelleme (`update_physics`) $\rightarrow$ kuralların uygulanması (`apply_rules`) $\rightarrow$ durum çıktısı oluşturma (`build_snapshot`). Alt sınıflar genel sırayı bozmadan belirli adımları özelleştirebilir.

#### 2. Bu Kalıpların Seçilme Nedenleri
Uygulama sürekli ilerleyen bir simülasyon döngüsüne ve anlık durum güncellemelerine dayanır. **Facade** kalıbı, adım çalıştırma ve durum alma çağrılarını sadeleştirerek kod tekrarını ve karmaşıklığı azaltır. **Template Method** kalıbı ise her döngü adımında aynı işlem sırasının korunmasını sağlar, zaman adımı kontrolünü standartlaştırır ve gelecekte farklı simülasyon adımı türlerinin eklenmesini kolaylaştırır.

#### 3. Benzer / Karıştırılabilir Kalıplardan Farkları
- **Facade ile Adapter Arasındaki Fark:** *Adapter*, uyumsuz bir arayüzü hedef arayüze dönüştürerek iki tarafı uyumlu hale getirir; *Facade* ise karmaşık alt sistemlere veya birden fazla işleme tek ve sade bir giriş noktası sunar.
- **Facade ile Mediator Arasındaki Fark:** *Mediator*, birbirini tanıyan birden fazla nesne arasındaki doğrudan etkileşimi ve iletişimi merkezileştirir; *Facade* ise nesneler arası iletişimi yönetmek yerine dışarıdan kullanımı basitleştirir.
- **Template Method ile Strategy Arasındaki Fark:** *Strategy*, çalışma zamanında tamamen değiştirilebilen bütün bir algoritmayı nesne olarak sunar; *Template Method* ise algoritmanın genel iskeletini ve adım sırasını sabit tutup yalnızca belirli adımların alt sınıflarda özelleştirilmesine izin verir.

#### 4. GitHub Güncellemeleri ve Teslim Süreci
Yapılan kod ve dokümantasyon değişiklikleri GitHub deposunun `main` dalına aktarılır; eğitmen notundaki son teslim/güncelleme süresi gözetilerek repoda **en az 2 farklı günde** `commit` bulunması sağlanır.

---

## 📂 Proje Klasör Yapısı

```text
mini-game-physics-engine/
├── backend/
│   ├── app/
│   │   ├── patterns/        # Factory, State, Observer, Composite, Command, Adapter, Facade ve Template modülleri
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