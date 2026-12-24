# 3D Mini Game Physics & Loop Engine

Bu proje, Python (**FastAPI**) tabanlı gerçek zamanlı bir oyun döngüsü ve fizik motoru ile **Three.js** destekli üç boyutlu web arayüzünü tek bir sunucu mimarisinde birleştiren bir yazılım tasarım kalıpları projesidir. Sistem, oyun döngüsünü, fizik/çarpışma adımlarını, komut akışını, veri uyarlamalarını ve varlık durumlarını backend tarafında yönetirken; **WebSocket** ve **REST API** aracılığıyla tarayıcıdaki 3B arayüzü anlık olarak senkronize eder.

---

## 🎯 Projenin Amacı ve Çalışma Mantığı

Projenin temel amacı, oyun mekaniklerini (döngü kontrolü, oyuncu hareket ve saldırı durumları, düşman üretimi, sahne hiyerarşisi, olay takibi, komut yürütme ve veri/arayüz uyarlama) modüler, okunabilir ve genişletilebilir bir yapıda kurgulamaktır.

- **Backend (`FastAPI` & `Uvicorn`):** Oyun motorunu (`GameEngine`), fizik güncellemelerini, `backend/app/patterns/` altındaki tasarım kalıbı bileşenlerini ve çift yönlü WebSocket iletişimini yönetir. Aynı zamanda `frontend/` klasöründeki statik arayüz dosyalarını sunarak tüm sistemi tek port (`8000`) üzerinden çalıştırır.
- **Facade ve Iterator:** REST uç noktaları `GameFacade` üzerinden oyun motoruna erişir; `/api/scene/objects` uç noktası ise Composite sahne ağacını `GameObjectIterator` ile düz bir nesne listesi olarak sunar.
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

### 7. Facade Pattern (Cephe Kalıbı)
- **Ne İşe Yarar?** Bir alt sistemdeki birden fazla bileşene erişimi, istemci için daha sade ve tek bir giriş noktası arkasında toplar.
- **Projede Nasıl Kullanılır?** `GameFacade`, FastAPI uç noktalarının oyun durumunu okuma, kontrol etme, düşman üretme, girdi verme ve saldırı başlatma işlemlerini tek bir nesne üzerinden gerçekleştirmesini sağlar.

### 8. Iterator Pattern (Yineleyici Kalıbı)
- **Ne İşe Yarar?** Bir koleksiyonun iç temsilini açığa çıkarmadan elemanlarının sırayla dolaşılmasını sağlar.
- **Projede Nasıl Kullanılır?** `GameObjectIterator`, Composite sahne ağacını derinlik öncelikli sırayla dolaşır. `GameFacade` bu iterator'ı kullanarak `GET /api/scene/objects` uç noktasında sahne nesnelerini düz bir liste halinde sunar.

---

## 📄 Tasarım Kalıpları Genişletme Raporu (1 Sayfa)

**Başlık:** Mini Fizik ve Oyun Döngüsü Motorunun (`mini-game`) **Facade** ve **Iterator** Tasarım Kalıplarıyla Genişletilmesi

#### 1. Eklenecek Özellikler
Proje, eğitmen notundaki listeden seçilen iki tasarım kalıbı (**Facade** ve **Iterator**) ile genişletilmiştir:
- **Facade Kalıbı (`GameFacade`):** REST API'nin oyun motoruna erişimi tek bir sade arayüzde toplanmıştır. Durumu görüntüleme, oyun döngüsünü başlatma/durdurma, adım ilerletme, sıfırlama, oyuncuyu canlandırma, düşman üretme, oyuncu girdisi gönderme ve saldırı başlatma işlemleri cephe üzerinden yapılır. Böylece uç nokta işleyicileri bu işlemlerin motor içindeki karşılıklarını ve koordinasyonunu bilmek zorunda kalmaz.
- **Iterator Kalıbı (`GameObjectIterator`):** Sahne kökünden başlayıp grupların çocuklarını derinlik öncelikli dolaşan bir yineleyici eklenmiştir. Yeni `GET /api/scene/objects` uç noktası bu dolaşımı kullanarak sahne hiyerarşisindeki düğümleri kimlik, ad, tür ve uygun düğümlerde rol/canlılık bilgileriyle düz bir liste olarak döndürür. Listeleme kodu, düğümlerin hangi grupta ne şekilde saklandığını kendisi yönetmez.

#### 2. Bu Kalıpların Seçilme Nedenleri
Mevcut motor; oyuncu, düşman üreticileri, sahne ağacı ve olay sistemi gibi ayrı sorumlulukları olan bileşenlerden oluşur. `GameFacade`, API katmanındaki tekrar eden doğrudan motor erişimlerini sadeleştirirken motorun mevcut işleyişini korur. Iterator ise sahne ağacı büyüdüğünde veya yeni grup katmanları eklendiğinde, sahne nesnelerini listeleyen istemcinin dolaşım algoritmasını değiştirmesini önler. Bu iki özellik birlikte, mevcut REST kontrolünü basitleştirir ve sahne ağacının hata ayıklama/inceleme için sorgulanmasını sağlar.

#### 3. Benzer / Karıştırılabilir Kalıplardan Farkları
- **Facade ile Adapter arasındaki fark:** Adapter, uyumsuz arayüzleri birbirine uydurmak için çağrıları/verileri dönüştürür. Facade ise uyumsuzluk çevirmek zorunda değildir; bir alt sistemin birden çok işlevini istemciye daha sade bir giriş noktasıyla sunar. `GameFacade`, API isteğini başka bir protokole dönüştürmek yerine ilgili motor işlemini çağırıp sonucu döndürür.
- **Facade ile Mediator arasındaki fark:** Mediator, birden fazla eş düzey bileşenin birbirleriyle nasıl haberleşeceğini merkezileştirir. Facade'ın temel amacı bileşenler arası iletişimi düzenlemek değil, alt sistemin istemciye görünen kullanımını basitleştirmektir.
- **Iterator ile Composite arasındaki fark:** Composite, sahne düğümlerini yaprak/grup olarak hiyerarşik biçimde yapılandırır ve bu yapıya tek tip işlemler uygular. Iterator ise bu hiyerarşiyi kurmaz; var olan düğümlerin sırayla dolaşılma biçimini sağlar. Bu projede Composite ağaç yapısını, Iterator da ağacı düz listeye çeviren dolaşımı sağlar.
- **Iterator ile Generator arasındaki fark:** Generator Python'da yinelenebilir sonuçlar üretmenin dil özelliği/uygulama tekniğidir; Iterator kalıbı ise dolaşım sorumluluğunu koleksiyondan ayıran tasarım yaklaşımıdır. Buradaki `GameObjectIterator`, kendi dolaşım durumunu (`_pending`) tutan ayrı bir nesnedir.

#### 4. GitHub Güncellemeleri ve Teslim Süreci
Kod ve dokümantasyon değişiklikleri GitHub deposuna son gönderim tarihinden bir hafta sonrasına, yani **08.01.2027** tarihine kadar aktarılmalıdır. Ödev koşulu gereği GitHub deposunda en az iki farklı takvim gününde commit bulunması beklenir; bu koşulun teslimden önce depo geçmişinde ayrıca doğrulanması gerekir.

---

## 📂 Proje Klasör Yapısı

```text
mini-game-physics-engine/
├── backend/
│   ├── app/
│   │   ├── patterns/        # Command, Adapter, Factory, State, Observer, Composite, Facade ve Iterator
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