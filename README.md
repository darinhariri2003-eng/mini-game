# 3D Mini Game Physics & Loop Engine

Bu proje, FastAPI ile çalışan küçük bir 2B arena oyununu Three.js kullanarak tarayıcıda 3B görünümle sunar. Oyuncu WASD/yön tuşlarıyla hareket eder ve Space ile saldırır; düşmanlar dalgalar halinde arenaya gelir. Amaç, oyun döngüsü, hareket/fizik, çarpışma, düşman üretimi ve sahne gösterimini çalışır bir örnek üzerinde bir araya getirirken tasarım kalıplarını da uygulamaktır.

Backend Python ile yazılmıştır. Oyun durumu `GameEngine` içinde tutulur; FastAPI REST uç noktalarını ve WebSocket bağlantısını sağlar. Tarayıcı arayüzü, sunucudan gelen oyun anlık görüntülerini (`snapshot`) kullanarak oyuncuyu, düşmanları, can/enerji çubuklarını, skoru ve sahne ağacını günceller. Three.js kütüphanesi CDN üzerinden yüklendiği için arayüzü görüntülerken internet bağlantısı gerekir.

---

## 🎯 Projenin Amacı ve Çalışma Mantığı

## Kurulum ve Çalıştırma

Gereksinimler: Python 3.10 veya üzeri ve Three.js CDN'i için internet bağlantısı.

PowerShell'de depo kök dizininden:

```powershell
cd .\backend
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Tarayıcıdan `http://127.0.0.1:8000` adresini açın. Oyun penceresindeki Başlat/Duraklat, Tek Kare, düşman üretme, Saldır, Canlandır ve Sıfırla kontrolleri kullanılabilir. PowerShell yürütme ilkesi sanal ortamı etkinleştirmeyi engellerse etkinleştirmeden de `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` ve `.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000` komutları çalıştırılabilir.

## Projenin Amacı ve Çalışma Mantığı

Oyun çalışırken ana akış şu şekildedir:

1. Tarayıcı klavye girdisini WebSocket üzerinden `{ "type": "input", "mx": ..., "my": ... }` biçiminde gönderir.
2. `WebSocketInputAdapter` girdiyi `MoveCommand` nesnesine çevirir; `CommandInvoker` bu komutu motor üzerinde çalıştırır.
3. Oyun adımı sahne nesnelerini günceller, düşman/oyuncu çarpışmalarını ve saldırı sonuçlarını hesaplar. Oyuncu durumları `PlayerContext` ve ilgili durum sınıflarıyla yönetilir.
4. `GameEngine` bir `snapshot` üretir. WebSocket üzerinden istemciye gönderilen bu veriler Three.js sahnesini, HUD değerlerini, olay günlüğünü ve Composite sahne ağacını günceller.
5. REST uç noktaları oyunu kontrol etme, düşman üretme ve sahne nesnelerini inceleme işlemlerini sağlar. REST kontrolleri `GameFacade` üzerinden motora erişir; yeni `/api/scene/objects` uç noktası `GameObjectIterator` ile sahne ağacını dolaşıp düz liste döndürür.

### REST API

| Yöntem | Yol | İşlev |
|---|---|---|
| `GET` | `/api/state` | Güncel oyun snapshot'ını döndürür. |
| `POST` | `/api/control/start` | Oyun döngüsünü başlatır. `pause`, `step`, `reset` ve `revive` eylemleri de desteklenir. |
| `POST` | `/api/spawn` | İstenen türde düşman üretir; örnek gövde: `{"enemy_type":"boss"}`. |
| `POST` | `/api/input` | Oyuncuya `mx` ve `my` hareket girdisi verir. |
| `POST` | `/api/attack` | Oyuncu saldırısını başlatır. |
| `GET` | `/api/scene/objects` | Sahne ağacındaki düğümleri düz liste halinde döndürür. |
| `WS` | `/ws` | Anlık oyun güncellemeleri ve istemci girdileri için WebSocket bağlantısı açar. |

### Testleri Çalıştırma

Backend klasöründe sanal ortam etkin durumdayken:

```powershell
python -m unittest discover -s tests -v
```

Testler WebSocket girdisinin komuta dönüştürülmesini, `GameFacade` işlemlerini ve `GameObjectIterator` dolaşım sırasını denetler.

---

## 🧩 Kullanılan Tasarım Kalıpları (Design Patterns) ve Görevleri

Projede `backend/app/patterns/` paketi altında aşağıdaki tasarım kalıpları modüler olarak uygulanmıştır; her birinin amacı ve projedeki işlevi aşağıda detaylandırılmıştır:

### 1. Command Pattern (Komut Kalıbı)
- **Ne İşe Yarar?** Bir isteği veya işlemi (örneğin hareket ya da zıplama/aksiyon komutunu) bağımsız bir nesne olarak kapsüller; komutu isteyen katman ile komutu çalıştıran motoru birbirinden ayırır.
- **Projede Nasıl Kullanılır?** `CommandInvoker` ve komut sınıfları (`GameCommand`, `MoveCommand`, `JumpCommand`), oyuncu veya istemci girdilerini doğrudan motor metotlarına sert bağlı olmadan işleyerek yürütür.

### 2. Adapter Pattern (Adaptör / Uyarlayıcı Kalıbı)
- **Ne İşe Yarar?** Arayüzü veya veri biçimi uyumsuz olan iki bileşenin birbiriyle çalışabilmesi için araya bir çevirici/uyarlayıcı katman koyar; mevcut sınıfların yapısını bozmadan uyumluluk sağlar.
- **Projede Nasıl Kullanılır?** `WebSocketInputAdapter`, WebSocket hareket girdisini `MoveCommand` nesnesine çevirir. `StateSnapshotAdapter` snapshot verisini sarmalamak için yardımcı bir sınıf olarak tanımlıdır; mevcut API yanıtları motor snapshot'ını doğrudan döndürür.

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