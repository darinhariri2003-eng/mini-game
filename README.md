# 3B Mini Game Physics & Loop Engine

Bu proje, Python (**FastAPI**) tabanlı gerçek zamanlı bir oyun döngüsü ve fizik motoru ile **Three.js** destekli üç boyutlu web arayüzünü tek bir sunucu mimarisinde birleştiren bir yazılım tasarım kalıpları projesidir. Sistem, oyun döngüsünü, fizik/çarpışma adımlarını ve varlık durumlarını backend tarafında yönetirken; **WebSocket** ve **REST API** aracılığıyla tarayıcıdaki 3B arayüzü anlık olarak senkronize eder.

---

## 🎯 Projenin Amacı ve Çalışma Mantığı

Projenin temel amacı, oyun mekaniklerini (döngü kontrolü, oyuncu hareket ve saldırı durumları, düşman üretimi, sahne hiyerarşisi, olay takibi ve simülasyon adımı yürütme) modüler, okunabilir ve genişletilebilir bir yapıda kurgulamaktır.

- **Backend (`FastAPI` & `Uvicorn`):** Oyun motorunu (`GameEngine`), fizik güncellemelerini, tasarım kalıbı bileşenlerini ve çift yönlü WebSocket iletişimini yönetir. Aynı zamanda `frontend/` klasöründeki arayüz dosyalarını sunarak tüm sistemi tek port (`8000`) üzerinden çalıştırır.
- **Frontend (`Three.js`, HTML, CSS, JavaScript):** Backend'den gelen anlık durum verilerini (`snapshot`) işleyerek 3B sahneyi, karakter ve düşman modellerini, saldırı görsellerini, canlı sahne ağacını ve olay günlüğünü gerçek zamanlı olarak günceller.

---

## 🧩 Kullanılan Tasarım Kalıpları (Design Patterns)

Projede tasarım kalıpları prensipleri doğrultusunda temel yapısal ve davranışsal kalıplar `backend/app/patterns/` altında modüler olarak uygulanmıştır:

### 1. Factory Method (Fabrika Kalıbı)
- **Ne İşe Yarar?** Farklı özelliklere, boyutlara ve can değerlerine (`HP`) sahip düşman birimlerinin (`Goblin` ve `Boss`) oluşturulma sürecini ana oyun döngüsünden ve arayüz tetikleyicilerinden ayırır.
- **Projede Nasıl Kullanılır?** Arayüzdeki düşman ekleme kontrolleri (`+ Goblin`, `+ Boss`) üzerinden gelen isteklerle ilgili düşman türü kendi özellikleriyle üretilir ve sahneye eklenir. Yeni bir düşman tipi eklendiğinde çekirdek döngü kodunun değiştirilmesi gerekmez.

### 2. State Pattern (Durum Kalıbı)
- **Ne İşe Yarar?** Oyuncunun oyun içindeki farklı hallerini karmaşık koşul blokları yerine ayrı durum sınıflarıyla yönetir.
- **Projede Nasıl Kullanılır?** Oyuncunun bekleme, hareket ve saldırı gibi durumları aktif hale geldikçe hareket davranışı, saldırı etkisi, kılıç/saldırı halkası görselleştirmesi ve durum bilgisi anlık olarak değişir.

### 3. Observer Pattern (Gözlemci Kalıbı)
- **Ne İşe Yarar?** Oyun motoru içinde oluşan olayların, motoru doğrudan değiştirmeden ilgili dinleyicilere ve arayüz panellerine aktarılmasını sağlar.
- **Projede Nasıl Kullanılır?** Döngünün başlatılması/duraklatılması, hasar alma veya düşman oluşturma gibi olaylar gerçekleştiğinde olay günlüğü (`Observer & Olay Günlüğü`), özet verileri ve ses ipuçları eşzamanlı olarak güncellenir.

### 4. Composite Pattern (Bileşik Kalıp)
- **Ne İşe Yarar?** Sahnedeki tekil nesneleri ve nesne gruplarını ağaç hiyerarşisinde aynı mantıkla yönetmeyi sağlar.
- **Projede Nasıl Kullanılır?** Ana sahne (`ArenaScene`), oyuncu (`Hero`), düşman grupları (`Wave Squad`) ve bireysel düşman düğümleri (`Leaf`) hiyerarşik bir ağaç yapısında tutulur ve arayüzdeki **Composite Sahne Ağacı** panelinde canlı olarak görüntülenir.

### 5. Facade Pattern (Cephe / Basitleştirilmiş Arayüz Kalıbı)
- **Ne İşe Yarar?** Alt sistemdeki adım çalıştırma ve durum alma işlemlerini tek ve sade bir arayüzde (`GameEngineFacade.step_and_snapshot`) toplar.
- **Projede Nasıl Kullanılır?** Kontrol ve WebSocket katmanları motorun iç ayrıntılarına doğrudan bağımlı kalmadan simülasyon adımını ilerletip güncel durum görüntüsünü (`snapshot`) tek çağrıyla alabilir.

### 6. Template Method Pattern (Şablon Metot Kalıbı)
- **Ne İşe Yarar?** Her simülasyon adımının (`SimulationStepTemplate.run_tick`) çalışma sırasını üst sınıfta sabitlerken belirli adımların özelleştirilmesine olanak tanır.
- **Projede Nasıl Kullanılır?** `StandardGameTick` ve temel şablon sınıfı; durum/zaman doğrulama (`validate_state`), fizik güncelleme (`update_physics`), kural uygulama (`apply_rules`) ve durum paketi oluşturma (`build_snapshot`) adımlarını sırasıyla yürütür.

*(Not: Katman ve veri uyumlamaları için `Command` ve `Adapter` bileşenleri de `backend/app/patterns/` paketinde yer alır.)*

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

```text
mini-game-physics-engine/
├── backend/
│   ├── app/
│   │   ├── patterns/        # Factory, State, Observer, Composite, Facade, Template, Command ve Adapter modülleri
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