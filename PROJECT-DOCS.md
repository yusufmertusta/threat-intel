SİBER TEHDİT İSTİHBARAT SİSTEMİ – PROJE DOKÜMANI
________________________________________
1. Proje Adı
Siber Tehdit İstihbarat Sistemi (Hybrid Threat Intelligence Platform)
________________________________________
2. Proje Amacı
Projenin temel amacı; kurumların siber tehditlere karşı savunma refleksini hızlandırmak, farklı güvenlik cihazlarından elde edilen tehdit verilerini normalize ederek saklamak, analiz etmek, güvenlik cihazlarına gerçek zamanlı entegre etmek ve ortak bir istihbarat havuzu oluşturmaktır.
________________________________________
3. Kapsam
3.1 On-Prem Çözüm
•	Syslog (CEF) log toplama
•	Log parser ve veritabanına kayıt
•	Custom black/white list yönetimi
•	Dashboard (istatistikler, grafikler, uyarılar)
•	EDL (External Dynamic List) yayınlama (Palo Alto, Fortinet vb. için)
•	Firewall API polling
•	Uyarı ve alarm sistemi
•	Cloud entegrasyonu (SSH tünel)
3.2 Cloud Çözüm
•	Tüm on-prem verilerinin merkezî olarak toplanması
•	OSINT ve USOM veri entegrasyonu
•	Reputation skoru hesaplama
•	False positive yönetimi
•	Cloud dashboard
•	Txt/JSON/STIX-TAXII yayınlama
•	Güvenlik kontrolleri, IP bazlı erişim kısıtlamaları
________________________________________
4. Mimarî Yapı
4.1 On-Prem Bileşenleri
•	Log Collector → syslog-ng / custom UDP listener
•	Log Parser → Python/Go
•	Local Database → PostgreSQL veya SQLite
•	Custom List Manager → Dashboard bileşeni
•	EDL Publisher → txt/json IOC dosya yayınlama
•	Dashboard UI → React.js
•	API Poller → Palo Alto / Fortinet hit count çekme
•	SSH Tünel Bağlantısı → Cloud veri transferi
4.2 Cloud Bileşenleri
•	Cloud API Layer → FastAPI / NestJS
•	Central Database → PostgreSQL
•	Reputation Engine → custom algoritma
•	Cloud Dashboard → React.js
•	OSINT/USOM Connectors → veri kaynakları API polling
•	Export Service → txt/json/stix-taxii endpoint
•	False Positive Yönetimi → Admin Panel
________________________________________
5. Teknolojiler table
Katman	Teknolojiler
Backend	Python (FastAPI), Node.js (NestJS)
Frontend	React.js + AntDesign
Veritabanı	PostgreSQL (Cloud), SQLite/PostgreSQL (On-Prem)
Veri Aktarımı	SSH Tünel + REST API
Log Toplama	rsyslog, syslog-ng
Export Formatları	txt, json, STIX/TAXII
Authentication	JWT, OAuth2
Deployment (Cloud)	Docker, Kubernetes
Monitoring	Prometheus, Grafana
________________________________________
6. Veritabanı Tasarımı
6.1 On-Prem
ThreatLogs
•	id (PK)
•	customer_id
•	device_id
•	log_datetime
•	source_ip
•	source_country
•	severity
•	type
•	threat_id_name
•	malicious_domain
•	malicious_hash
•	count
•	source_flag (A / M)
CustomLists
•	id
•	customer_id
•	list_type
•	ioc_value
•	description
•	created_at
•	shared_with_cloud
________________________________________
6.2 Cloud
CloudAggregatedIOC
•	id
•	ioc_value
•	ioc_type
•	first_seen
•	last_seen
•	reputation_score
•	sources (json)
OsintSources
•	id
•	name
•	is_paid
•	api_url
•	last_updated
FalsePositiveReports
•	id
•	ioc_value
•	customer_id
•	reason
•	reported_at
•	status
________________________________________
7. Modül Bazlı İşlevsel Açıklama
7.1 On-Prem
•	Log Collector
o	Syslog protokolü
o	CEF parsing
•	Parser Engine
o	Internal IP filtreleme
o	Duplicate detection
o	Domain extraction
•	Dashboard
o	Entegrasyon durumu
o	Log volume grafik ve raporları
o	Uyarı Container:
	Son 30 dk log yoksa
	Ortalama log düşüşü
	Cloud download problemi
•	Custom List Yönetimi
o	Black/Whitelist UI
o	Cloud paylaş opsiyonu
•	EDL Publisher
o	txt/json IOC listesi
o	Security devices entegrasyonu
•	Firewall API Poller
o	Palo Alto / Fortinet hit count
________________________________________
7.2 Cloud
•	Cloud Dashboard
o	IOC listeleri
o	False positive bildirimi
o	Export:
	txt
	json
	STIX/TAXII
•	Reputation Engine
o	Farklı kaynaklardan IOC eşleşme oranı
o	Attack ID sayısı
o	On-prem sayısı
o	Reputation servis sonuçları
•	OSINT/USOM Connectors
o	Paralel kaynak polling
o	Paralı/ücretsiz ayrımı
•	Admin Panel
o	False Positive queue
o	IOC kaldırma opsiyonu
•	Export Service
o	txt, json veya stix-taxii endpoint
________________________________________
8. Uyarı ve Güvenlik Özellikleri
•	Syslog TLS desteği
•	Cloud API → mTLS veya IP whitelisting
•	GDPR uyumluluğu
•	Audit log
•	Cloud erişimi → Role-based Access Control (RBAC)
•	Minimum On-Prem footprint
•	Dosya imzası (hash) kontrolü


__________________ DOC 2 ______________________


ON-Prem Neler yapar
 Güvenlik cihazlarından CEF syslog formatında loglar on-prem e gönderilir.  
Logların geldiği on-prem gelen logları parse eder ve veri tabanına yazar.
Parse edilecek veriler. Veri tabanı sütunları
		
-	Customer ID
-	Device ID (Farklı güvenlik ürünlerinden log geleceği için)
-	Log Zaman bilgisi başlığında yıl-ay-gün olmalı, saat  24 saat  (2025-06-25 09:39:28)
-	Source IP
-	Source Country
-	Severity (critical, high, medium)
-	Type (Vulnerability, Spyware)
-	Threat ID /Name
-	Zararlı Domain
-	Zararlı dosya hash bilgisi
-	Count
-	M/A bu alandaki A cihazlardan geldiğini, M elle oluşturulmuş blacklist den geldiğini gösterecek. 
Veriler yazılırken bazı kontroller gerekmektedir. 
-	Source ip eğer internal ip bloklarında ise (10.0.0.0/8 gibi) bu saldırgan olarak kabul edilmez ve zararlı ip listesine eklenmez
-	Aynı ip den gelen aynı Threat ID/Name olan kayıtlarda sadece db deki count değeri artmalı
-	Threth ID /name alanında 2 noktadan sonraki yer alan domain adı alınır parantez içindeki id silinir, zararlı domain alanına yazılır
o	Generic: 
o	Malicious_NRD:
o	dga:
Cloud Sunucuda birleştirilmiş zararlı içerik dosyasını belirli periodda (5 dk )indirir. 
Indirilen içerik dosyasında ip adresleri, domain adresleri ve zararlı dosya hash bilgileri yer almaktadır. Burdaki bilgilerden ip, domain bilgisi, usom listesi, osint , kendi oluşturdukları blacklistleri gibi elde edilen ipler  txt ve JSON formatında yayınlanır. 

On-prem üzerinde bu kaynaklar yanlarında checkbox olacak sekilde listelenir ayarlarda ve müşteri hangilerini seçerse onunla ilgili çıktı oluşur. Path de yanında görüntülenir.  
Farklı istihbarat kaynaklarını sunarken müşteriye seçme şansı da vereceğiz. Çok fazla kaynak olacağı için, paralı parasız olanları ayrıca seçme şansı vereceğiz. Müşteri aslında doğal olarak bu paralı kaynakları satın almış da olacak
(Whitelist sadece on-premde) )Müşteri bu ekranda kendisi de blacklist ve whitelist  oluşturabilecektir. O liste de burda opsiyon olarak sunulacaktır. Custom List gibi bir ifade ile en solda ustte dashboard dan sonra altında gelecek. Müşteri buna tıkladığında blacklist ve whitelist   ayrı başlıklarda ip ve açıklama için inputbox olacak. Kayıt eklendiğinde hemen altında gridde ip açıklama ve kayıt giriş tarihi olacak.  
Blacklist Başlığının hemen altında bu listeyi paylaş checkbox ı olacak. İşaretlenirse bu liste de Cloud sunucuya iletilecek listeye eklenecek Veri tabanındaki ilgili sütunda M harfi ile Cloud a iletilecek.. Ama bu liste reputation kontrolü olmadan  ana listeye eklenmeyecek. Bunu başka bir istihbarat kaynağı gibi düşünüyorum. 
Örneğin:
10.6.100.33/txt/iplist.txt
10.6.100.33/txt/domainlist.txt
10.6.100.33/txt/usomip.txt
10.6.100.33/txt/CustomBlackList.txt
10.6.100.33/txt/CustomWhiteList.txt
Bu adresler üzerinden güvenlik ürünleri entegrasyonu sağlanır. Palo alto için EDL tanımlanır  ve bu adresler tanımlanır. EDL objesi yeni bir kurala bloklanacak sekilde source alanına eklenir. 
Clouddan aldigi ip bilgileri ile Stix/Taxii clientları besleyebilecektir.   Arbor ile test yapılacak. Burdaki collection lar yine IOC (IP), domain, usom, soint, blacklist şeklinde olacak.


Bu kural ın hit sayısı palo alto/Fortinet üzerinden api ile çekilir ve ara yüzde saatlik günlük haftalık aylık periodlarda bu sayı gösterilir ki paylaştığımız iplerin etkinliği ortaya konur. 

On-prem dashbord da şunlar yer alır.
En ustte sagda kullanıcı bilgisi ve logout.
Solda menu en altta settings ayarlar olur.


-	Bir uyarılar container en üstte;
o	 Bir log kaynagindan 30 dk içerisinde log gelmediyse,
o	Guncel dosyayı clouddan download edemediyse
o	Ekli olmayan bir kaynaktan syslog geliyorsa
o	Gelen log sayısı ortalamanın 1/10 una düşerse
warning olarak listelenir. 

-	Baska bir container Entegre olduğu ürünler firewall, ddos, XDR ne eklenirse ip si ve durum bilgisi gösterilecek. Liste gibi olacak hangi üründen log alındığı görülecek
-	Sunucu ile ilgili durum bilgileri yer alacak . Publish edip etmediği. Path bilgisi Download ettiği son dosya tarihi.

-	Altta günlük gelen log sayısı haftalık aylık tümü kutucuklar 5 dk güncellenir.
-	Grafik bilgiler container ı burda combobox ile günlük aylık tümü değiştirilebilecek
o	Gelen attack type pay grafiği
o	Gelen ülke pay grafik
o	Gelen atak severity pay grafiği
o	Gelen log sayıları günlük pay grafik (bar)
o	Top 5 Attack ID/Name

Üretilen veriler Cloud sunucuya gönderilir ve orda tüm on-premler den gelen veriler birleştirilip ortak bir veri tabanı oluşturulur.


On-prem Settings ekranı (Google gibi tek bir sayfa olabilir)
Customer ID kısmı Settings kısmında eklenebilir. Manuel kurulumda eklenecek.
Warningler mail olarak atılması için smtp ayar alanı  

Cloud sunucu
Tüm on-prem lerden gelen tüm veri burda toplanır.
Db deki  ip adresleri, domain adresleri ve zararlı dosya hash bilgileri yer almaktadır. Burdaki bilgilerden ip ve domain bilgisi txt formatında yayınlanır. Çünkü bazı müşteriler on-prem kurulumu istemeyecek, doğrudan burdan veri çekmek isteyebilecektir. Buraya erişimler kısıtlı olacak ve güvenlik duvarından ip kısıtı ile erişim kontrolü yapılacaktır. 

Müşteri bu ekranda kendisi de bir liste oluşturabilecektir. O liste de burda opsiyon olarak sunulacaktır. Custom List gibi bir ifade ile en solda ustte dashboard dan sonra altında gelecek. Müşteri buna tıkladığında ip ve açıklama için 2 ayrı  inputbox olacak. Kayıt eklendiğinde hemen altında gridde ip açıklama ve kayıt giriş tarihi olacak. 
Txt gibi json çıktısı da olacaktır.

Örneğin:
212.34.16.23/txt/iplist.txt
212.34.16.23/txt/domainlist.txt
212.34.16.23/txt/ CustomBlackList.txt
212.34.16.23/txt/usom.txt
212.34.16.23/txt/osint.txt

Stix/Taxii clientları besleyebilecektir.   Arbor ile test yapılacak. On-prem istemeyenler için.
Burdaki collection lar yine IOC (IP), domain, usom, osint, blacklist şeklinde olacak.


OSINT kaynaklardan veri alacaktır. Her bir kaynağı ayrı bir db üzerinde tutacaktır. Bunları sunarken müşteriye seçme şansı da vereceğiz. Çok fazla kaynak olacağı için, paralı parasız olanları ayrıca seçme şansı vereceğiz. Müşteri aslında doğal olarak bu paralı kaynakları satın almış da olacaklar.
USOM dan verileri alacak ve kontrole tabi tutacaktır. (Liste son 1 yıllık veriye indirgenecek)

IP Reputation bilgisi bu sunucuda oluşturulacaktır. Algoritması net değil ama şimdilik;
-	Diğer istihbarat kaynaklarından harvest edilen listelerde  aynı ip ye rastlanması
-	Bir ip nin birden fazla Attack ID ile oluşan trafiği olması
-	Bir ip nin birden fazla on-premden gelmiş olması.
-	IP reputation sorgu yapılan servislerden gelen sonuçlar.
Müşteri Cloud ekranına kendi kullanıcı ile girecek. Kaydı kendi yapamayacak. Satın alma gerçekleşince hesap oluşturulacak.
Cloud ekranında tüm istihbarat ipleri görebilecek ve false positive durumlar için sorgu yapıp karşısına çıkan ip için kaydın en sağında yer alacak false/positive bildir seçeneği ile bize bir bildirim yapacak. Bu bildirimde açıklama da eklemesi zorunlu olacak. F/P bildirimleri bizim girebildiğimiz admin panel üzerinde soldaki menüde kuyruk şeklinde görülecek. Burdan manuel kontrol edilerek kaldırılacak. IP yi kaldır seçeneği burda olacak. Talep yoğunluğuna göre tüm ipleri kaldır seçeneği de olacak.
Db de her bir kayıt için first seen/ last seen alanı olmalı
