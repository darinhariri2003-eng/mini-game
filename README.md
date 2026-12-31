# 3D Mini Game Physics & Loop Engine

Bu proje, FastAPI ile çalışan küçük bir 2B arena oyununu Three.js kullanarak tarayıcıda 3B görünümle sunar. Oyuncu WASD/yön tuşlarıyla hareket eder ve Space ile saldırır; düşmanlar dalgalar halinde arenaya gelir. Amaç, oyun döngüsü, hareket/fizik, çarpışma, düşman üretimi ve sahne gösterimini çalışır bir örnek üzerinde bir araya getirirken tasarım kalıplarını da uygulamaktır.

Backend Python ile yazılmıştır. Oyun durumu `GameEngine` içinde tutulur; FastAPI REST uç noktalarını ve WebSocket bağlantısını sağlar. Tarayıcı arayüzü, sunucudan gelen oyun anlık görüntülerini (`snapshot`) kullanarak oyuncuyu, düşmanları, can/enerji çubuklarını, skoru ve sahne ağacını günceller. Three.js kütüphanesi CDN üzerinden yüklendiği için arayüzü görüntülerken internet bağlantısı gerekir.

---

## Proje Özeti

Bu çalışma, tasarım kalıplarını çalışan bir uygulama üzerinde göstermek için hazırlanmış tek oyunculu bir arena prototipidir. Oyun kuralları ve çarpışmalar sunucudaki Python motorunda hesaplanır; tarayıcı ise sunucudan gelen durumu Three.js ile 3B olarak çizer. Böylece oyun dünyasının 2B koordinatları ile sunum katmanının 3B görselleştirmesi birbirinden ayrılır.

Öne çıkan özellikler:
- WASD/yön tuşlarıyla hareket, Space ile saldırı; can ve enerji takibi.
- Goblin ve boss düşman üretimi, dalga ilerlemesi, skor ve çarpışmalar.
- REST API ile kontrol ve WebSocket ile anlık oyun durumu/girdi aktarımı.
- Olay günlüğü, ses ipuçları ve Composite sahne ağacı.
- Facade üzerinden sade REST erişimi ve Iterator ile sahne düğümlerini listeleme.
- Proje bağlamında yerel RAG kaynak arama, Tool Use ile oyun araç çağrıları ve Guardrail güvenlik denetimi.

### Yapay Zekâ Tasarım Kalıbı Görevleri

#### Görev 1 - RAG ve Guardrail
- **RAG (`ProjectRAG`):** README ve ana motor/pattern dosyalarından proje bağlamını anahtar kelimelere göre arar; sorguya göre ilgili belge kaynaklarını döndürür.
- **Guardrail (`Guardrail`):** Boş sorguları, 500 karakter sınırını aşan girişleri ve sistem istemini açığa çıkarma veya dosya silme gibi tehlikeli talimatları engeller.
- **Uç nokta:** `POST /api/ai/query`, güvenli giriş için RAG kaynaklarını ve metin yanıtını döndürür.

#### Görev 2 - Tool Use
- **Tool Use (`GameToolUse`):** Türkçe veya İngilizce oyun talimatlarını tanır ve `spawn_enemy`, `attack` veya oyun kontrol araçlarını çalıştırır.
- **Desteklenen araçlar:** Goblin/Boss üretme, saldırı, başlatma, duraklatma ve sıfırlama.
- **Orkestrasyon (`AIOrchestrator`):** Guardrail kontrolünden geçen sorgular için önce güvenlik doğrulaması, ardından RAG araması ve Tool Use çağrıları uygulanır.
- `unittest` tabanlı birim/API testleri ve GitHub Actions üzerinde otomatik test.

### Mimari ve Veri Akışı

```mermaid
flowchart LR
    Browser[Tarayıcı / Three.js] <-->|Snapshot ve WebSocket girdisi| WS[FastAPI WebSocket]
    Browser -->|REST kontrolleri| API[FastAPI REST API]
    WS --> Adapter[WebSocketInputAdapter]
    Adapter --> Command[CommandInvoker / MoveCommand]
    API --> Facade[GameFacade]
    Command --> Engine[GameEngine]
    Facade --> Engine
    Engine --> State[State: oyuncu davranışı]
    Engine --> Factory[Factory: düşman üretimi]
    Engine --> Composite[Composite: sahne ağacı]
    Engine --> Observer[Observer: olay ve ses bildirimi]
    Facade --> Iterator[GameObjectIterator]
    Iterator --> Composite
```

WebSocket üzerinden gelen hareket mesajı önce `WebSocketInputAdapter` ile `MoveCommand` biçimine çevrilir ve `CommandInvoker` aracılığıyla çalıştırılır. Her oyun adımında `GameEngine` sahneyi ve oyuncu durumunu günceller, çarpışmaları çözer ve istemciye bir snapshot gönderir. REST istekleri `GameFacade` üzerinden motora gider; sahne listesi istendiğinde Facade, Iterator ile Composite ağacını dolaşır.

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

Sunucu çalışır durumda değilse önce `http://127.0.0.1:8000/api/health` adresini kontrol edin. Bu adres `{"status":"ok"}` yanıtını vermelidir. Arayüz sunucudan yayınlandığında API ve WebSocket adresleri otomatik olarak aynı kökten seçilir; bu nedenle sabit yerel adreslerin GitHub Pages veya uzak bir sunucu üzerinde çalışmasına bağlı değildir.

## Oyun Akışı

Oyun çalışırken ana akış şu şekildedir:

1. Tarayıcı klavye girdisini WebSocket üzerinden `{ "type": "input", "mx": ..., "my": ... }` biçiminde gönderir.
2. `WebSocketInputAdapter` girdiyi `MoveCommand` nesnesine çevirir; `CommandInvoker` bu komutu motor üzerinde çalıştırır.
3. Oyun adımı sahne nesnelerini günceller, düşman/oyuncu çarpışmalarını ve saldırı sonuçlarını hesaplar. Oyuncu durumları `PlayerContext` ve ilgili durum sınıflarıyla yönetilir.
4. `GameEngine` bir `snapshot` üretir. WebSocket üzerinden istemciye gönderilen bu veriler Three.js sahnesini, HUD değerlerini, olay günlüğünü ve Composite sahne ağacını günceller.
5. REST uç noktaları oyunu kontrol etme, düşman üretme ve sahne nesnelerini inceleme işlemlerini sağlar. REST kontrolleri `GameFacade` üzerinden motora erişir; yeni `/api/scene/objects` uç noktası `GameObjectIterator` ile sahne ağacını dolaşıp düz liste döndürür.

### REST API

| Yöntem | Yol | İşlev |
|---|---|---|
| `GET` | `/api/health` | Sunucu durumunu kontrol eder. |
| `GET` | `/api/state` | Güncel oyun snapshot'ını döndürür. |
| `POST` | `/api/control/start` | Oyun döngüsünü başlatır. `pause`, `step`, `reset` ve `revive` eylemleri de desteklenir. |
| `POST` | `/api/spawn` | `goblin` veya `boss` türünde düşman üretir; bilinmeyen tür `400` döndürür. Örnek: `{"enemy_type":"boss"}`. |
| `POST` | `/api/input` | Oyuncuya `mx` ve `my` hareket girdisi verir. |
| `POST` | `/api/attack` | Oyuncu saldırısını başlatır. |
| `GET` | `/api/scene/objects` | Sahne ağacındaki düğümleri düz liste halinde döndürür. |
| `POST` | `/api/ai/query` | RAG, Tool Use ve Guardrail katmanlarıyla güvenli oyun sorgusu çalıştırır. |
| `WS` | `/ws` | Anlık oyun güncellemeleri ve istemci girdileri için WebSocket bağlantısı açar. |

FastAPI tarafından üretilen etkileşimli API belgesi oyun çalışırken `http://127.0.0.1:8000/docs` adresindedir. `POST /api/input` gövdesi `{"mx": 1, "my": 0}`; `POST /api/spawn` gövdesi `{"enemy_type": "boss"}` biçimindedir. Hareket girdileri sonlu sayılar olmalıdır; geçersiz istek gövdeleri `422`, bilinmeyen düşman türü ve `/api/control/{action}` için desteklenmeyen eylem `400` hatası döndürür.

### Testleri Çalıştırma

Backend klasöründe, sanal ortam etkin durumdayken geliştirme/test bağımlılıklarını ve tüm testleri şu şekilde kurup çalıştırabilirsiniz:

```powershell
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```

Testler komut/adaptör dönüşümünü, Facade ve Iterator davranışını, Observer bildirimlerini, geçersiz girdilerin reddedilmesini, oyun motorunun kare güncellemesini ve REST/WebSocket uç noktalarını denetler. Her `push` ve pull request'te `.github/workflows/tests.yml`, testleri Python 3.10, 3.12 ve 3.14 üzerinde otomatik çalıştırır.

---

## 🧩 Kullanılan Tasarım Kalıpları (Design Patterns) ve Görevleri

Projede `backend/app/patterns/` paketi altında aşağıdaki tasarım kalıpları modüler olarak uygulanmıştır; her birinin amacı ve projedeki işlevi aşağıda detaylandırılmıştır:

### 1. Command Pattern (Komut Kalıbı)
- **Ne İşe Yarar?** Bir isteği veya işlemi (örneğin hareket ya da zıplama/aksiyon komutunu) bağımsız bir nesne olarak kapsüller; komutu isteyen katman ile komutu çalıştıran motoru birbirinden ayırır.
- **Projede Nasıl Kullanılır?** WebSocket hareket girdisi `MoveCommand` nesnesine çevrilir ve `CommandInvoker` tarafından çalıştırılır. `JumpCommand` genişletme amacıyla tanımlıdır; mevcut arayüzde zıplama girdisi yoktur.

### 2. Adapter Pattern (Adaptör / Uyarlayıcı Kalıbı)
- **Ne İşe Yarar?** Arayüzü veya veri biçimi uyumsuz olan iki bileşenin birbiriyle çalışabilmesi için araya bir çevirici/uyarlayıcı katman koyar; mevcut sınıfların yapısını bozmadan uyumluluk sağlar.
- **Projede Nasıl Kullanılır?** `WebSocketInputAdapter`, WebSocket mesaj alanlarını `MoveCommand` parametrelerine uyarlar. `StateSnapshotAdapter` yardımcı sınıfı tanımlıdır; mevcut API yanıtları motor snapshot'ını doğrudan döndürür.

### 3. Factory Method (Fabrika Metodu Kalıbı)
- **Ne İşe Yarar?** Nesne üretim mantığını doğrudan çağıran koddan (oyun döngüsü veya API/UI tetikleyicileri) ayırır; yeni bir nesne tipi eklendiğinde mevcut döngü kodunu değiştirmeden üretim fabrikaları üzerinden üretilmesini sağlar.
- **Projede Nasıl Kullanılır?** Arayüzdeki düşman ekleme kontrolleri (`+ Goblin`, `+ Boss`) üzerinden gelen isteklerde ilgili fabrika seçilen düşmanı kendi `HP`, boyut ve davranış özellikleriyle oluşturup sahneye ekler.

### 4. State Pattern (Durum Kalıbı)
- **Ne İşe Yarar?** Bir nesnenin iç durumu değiştiğinde davranışını değiştirmesini sağlar; bunu uzun ve karmaşık `if/else` blokları yerine ayrı durum sınıflarıyla yönetir.
- **Projede Nasıl Kullanılır?** Oyuncunun bekleme, hareket veya saldırı gibi durumları değiştiğinde hareket kabiliyeti, saldırı etkisi, görsel geri bildirimler ve durum bilgisi ilgili durum sınıfı üzerinden yönetilir.

### 5. Observer Pattern (Gözlemci Kalıbı)
- **Ne İşe Yarar?** Bir nesnede önemli bir olay gerçekleştiğinde, ona bağlı gözlemcilerin otomatik olarak bilgilendirilmesini sağlar; böylece olay üreten motor ile olayları tüketen bileşenler birbirine sıkı bağlı kalmaz.
- **Projede Nasıl Kullanılır?** Her oyun karesinde `GameLoopSubject`, `UINotifier` ve `AudioEngine` gözlemcilerine snapshot bildirir. Oyun olaylarının metin günlüğü ise ayrıca `record_event` ile tutulur.

### 6. Composite Pattern (Bileşik Kalıp)
- **Ne İşe Yarar?** Bireysel nesneleri ve nesne gruplarını aynı temel arayüz altında toplayarak ağaç hiyerarşisinde tek tip işlem yapılmasını sağlar.
- **Projede Nasıl Kullanılır?** Ana sahne, oyuncu, düşman grupları ve bireysel düşman düğümleri hiyerarşik bir ağaç yapısında tutulur ve arayüzdeki **Composite Sahne Ağacı** panelinde canlı olarak gösterilir.

### 7. Facade Pattern (Cephe Kalıbı)
- **Ne İşe Yarar?** Bir alt sistemdeki birden fazla bileşene erişimi, istemci için daha sade ve tek bir giriş noktası arkasında toplar.
- **Projede Nasıl Kullanılır?** `GameFacade`, REST uç noktalarının snapshot okuma, kontrol, düşman üretme, girdi ve saldırı işlemlerini tek bir nesne üzerinden gerçekleştirmesini sağlar.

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
├── .github/
│   └── workflows/
│       └── tests.yml        # Push ve pull request için otomatik test
├── backend/
│   ├── app/
│   │   ├── patterns/        # Command, Adapter, Factory, State, Observer, Composite, Facade ve Iterator
│   │   ├── __init__.py
│   │   ├── main.py          # FastAPI uygulaması, WebSocket bağlantısı ve statik dosya sunumu
│   │   ├── engine.py        # GameEngine oyun döngüsü ve fizik hesaplamaları
│   │   └── models.py        # Girdi ve üretim veri modelleri
│   ├── tests/              # Birim ve API testleri
│   ├── requirements.txt
│   └── requirements-dev.txt
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js               # Three.js 3B sahne ve WebSocket istemcisi
├── .gitignore
└── README.md