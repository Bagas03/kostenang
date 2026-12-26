const KOS=[
['melati','Kos Putri Melati','Pabelan',650,212,800,4.8,32,'putri','melati',0,2,['wifi','cctv','kmd','dapur'],'12 Agustus','Bu Ratna',1],
['kenanga','Kos Kenanga','Pabelan',680,22,820,4.7,27,'putri','langit_a',0,1,['wifi','kmd','dapur','parkir'],'9 Agustus','Bu Yuni',1],
['anggrek','Kos Putri Anggrek','Gonilan',720,285,780,4.6,19,'putri','ungu_a',0,3,['wifi','cctv','kmd','parkir'],'5 Agustus','Bu Lastri',0],
['ayu','Griya Ayu','Pabelan',740,160,830,4.7,41,'putri','kunyit_c',0,1,['wifi','ac','kmd','cctv'],'11 Agustus','Bu Retno',0],
['dahlia','Kos Putri Dahlia','Pabelan',780,255,760,4.5,15,'putri','bata_c',0,2,['wifi','kmd','parkir','dapur'],'2 Agustus','Pak Joko',0],
['teduh','Kos Rumah Teduh','Gonilan',800,100,840,4.8,36,'putri','hijau_c',0,1,['wifi','ac','kmd','dapur'],'10 Agustus','Bu Nur',0],
['cempaka','Kos Putri Cempaka','Pabelan',860,50,690,4.4,12,'putri','langit_b',0,4,['wifi','dapur','parkir','cctv'],'28 Juli','Bu Wati',0],
['mawar','Kos Putri Mawar','Gonilan',880,190,650,4.3,22,'putri','sri_c',0,2,['wifi','dapur','parkir','cctv'],'30 Juli','Bu Tini',0],
['hijau','Kos Hijau Asri','Gonilan',900,330,750,4.6,21,'putri','hijau',0,2,['wifi','kmd','parkir','dapur'],'8 Agustus','Pak Hadi',1],
['omah','Omah Putri','Makamhaji',950,74,600,4.2,9,'putri','kunyit_a',0,3,['wifi','dapur','parkir','cctv'],'25 Juli','Bu Marni',0],
['endang','Kos Bu Endang','Makamhaji',960,235,640,4.3,14,'putri','ungu_b',0,2,['wifi','dapur','cctv','parkir'],'1 Agustus','Bu Endang',0],
['sri','Kos Bu Sri Putri','Pabelan',980,135,700,4.5,18,'putri','sri',0,1,['wifi','cctv','dapur','parkir'],'6 Agustus','Bu Sri',1],
['sakura','Kos Putri Sakura','Pabelan',420,300,1100,4.9,48,'putri','kunyit_c',1,1,['wifi','ac','kmd','cctv'],'13 Agustus','Bu Ida',0],
['safira','Kos Safira','Gonilan',560,150,950,4.7,25,'putri','ungu_b',1,2,['wifi','ac','kmd','dapur'],'7 Agustus','Bu Rina',0],
['flamboyan','Kos Putri Flamboyan','Kartasura',1600,4,650,4.6,17,'putri','sri_c',1,3,['wifi','kmd','parkir','dapur'],'3 Agustus','Bu Asih',0],
['teratai','Kos Putri Teratai','Kartasura',1450,205,550,4.4,11,'putri','langit_b',1,5,['wifi','dapur','parkir','cctv'],'27 Juli','Pak Min',0],
['garuda','Kos Putra Garuda','Pabelan',580,345,750,4.5,23,'putra','polos_a',0,2,['wifi','kmd','parkir','cctv'],'4 Agustus','Pak Bowo',0],
['mandiri','Kos Putra Mandiri','Gonilan',820,300,700,4.4,16,'putra','polos_c',0,3,['wifi','dapur','parkir','cctv'],'31 Juli','Pak Agus',0],
['sejahtera','Kos Sejahtera','Makamhaji',900,176,680,4.1,13,'campur','bata_a',0,2,['wifi','dapur','parkir','kmd'],'29 Juli','Bu Siti',0]
].map(a=>({id:a[0],n:a[1],ar:a[2],d:a[3],a:a[4],p:a[5],r:a[6],u:a[7],t:a[8],im:a[9],mir:a[10],left:a[11],fac:a[12],ok:a[13],own:a[14],lab:a[15]}));
const K=Object.fromEntries(KOS.map(k=>[k.id,k]));
const FAC={wifi:['wifi','WiFi'],cctv:['cctv','CCTV'],kmd:['shower-head','KM dalam'],dapur:['cooking-pot','Dapur'],ac:['air-vent','AC'],parkir:['bike','Parkir']};
const CEK=[['jendela','Jendela dan udara',3,1,430,'Ini jendelanya, Mbak. Menghadap halaman, jadi siang tidak perlu lampu.'],['colok','Colokan listrik',62,-10.5,600,'Colokannya dua di dinding ini, sakelar lampunya di sebelahnya.'],['km','Kamar mandi',166.5,-6,470,'Kamar mandinya di dalam. Ada shower dan kloset duduk.'],['wifi','Sinyal WiFi',181.5,8,700,'Router-nya dekat pintu. Barusan saya tes, dapat 42 Mbps.'],['kunci','Kunci pintu',193,-11.5,660,'Kuncinya satu untuk kamar ini, dan ada grendel dari dalam.']];
const KAMAR=[['2A','ok'],['2B','no'],['2C','no'],['2D','ok'],['2E','no'],['2F','no']];
const HARI=[['Sab',22],['Min',23],['Sen',24],['Sel',25],['Rab',26],['Kam',27],['Jum',28],['Sab',29],['Min',30],['Sen',31]];
const HP={Sen:'Senin',Sel:'Selasa',Rab:'Rabu',Kam:'Kamis',Jum:'Jumat',Sab:'Sabtu',Min:'Minggu'};
const JDW=[['Sab',15],['Min',16],['Sen',17],['Sel',18]];
const JAM=[['09.00',0],['10.00',1],['13.00',1],['16.00',1],['19.30',1]];
const FAQ=[
['bayar','Kapan DP diteruskan ke pemilik?','Setelah kamu check-in dan menekan tombol Kamar sesuai. Sebelum itu, DP ditahan KosTenang.'],
['bayar','Bagaimana cara membatalkan pesanan?','Buka Pesanan saya di menu Profil, lalu pilih Batalkan pesanan. DP kembali penuh sampai 7 hari sebelum tanggal masuk.'],
['checkin','Kamar tidak sesuai foto, harus apa?','Jangan tekan Kamar sesuai. Pilih Laporkan kamar, lalu kirim foto. DP dikembalikan setelah laporan dicek.'],
['bayar','Pembayaran belum masuk, apa uangnya hilang?','Tidak. Bank kadang terlambat mengirim konfirmasi. Tunggu 5 menit, lalu tekan Cek lagi. Jangan bayar dua kali.'],
['survei','Bagaimana cara survei tanpa datang?','Buka halaman kos, pilih Jadwalkan survei, lalu tentukan hari dan jamnya. Pemilik menunjukkan kamar lewat video call.'],
['cari','Kenapa kos yang saya cari tidak muncul?','Mungkin filternya terlalu ketat. Lepas satu filter, misalnya jarak atau harga, lalu lihat hasilnya.'],
['cari','Apa arti label Terverifikasi?','Foto, alamat, dan rincian biayanya sudah dicek langsung oleh tim KosTenang. Tanggal pengecekannya selalu ditulis.'],
['mulai','Bagaimana mengulang tur aplikasi?','Buka menu Profil, lalu pilih Ulangi tur aplikasi.'],
['akun','Bagaimana mengganti nomor HP?','Buka menu Profil, pilih nama kamu, lalu ganti nomor HP. Kode verifikasi dikirim ke nomor baru.'],
['checkin','Apa yang dibawa saat check-in?','Cukup tunjukkan kode booking dan KTP. Kode booking tetap bisa dibuka tanpa internet.']];
const KAT=[['mulai','play','Mulai pakai'],['cari','search','Cari kos'],['survei','video','Survei virtual'],['bayar','shield-check','Bayar Aman'],['checkin','key-round','Check-in'],['akun','user','Akun']];
const NOTE={
tur:[9,'Tur awal','Bantuan dan dokumentasi','Tutorial tiga langkah untuk pengguna baru. Bisa dilewati, dan bisa dibuka lagi dari menu Profil.','Tekan Lanjut, atau Lewati kalau sudah paham.'],
beranda:[1,'Beranda','Konsistensi','Kolom cari ada di atas karena itu tugas pertama pengguna. Menu bawah tetap sama di semua halaman utama.','Ketuk kolom cari.'],
cari:[2,'Cari kos','Kendali pengguna','Filter yang aktif selalu terlihat dan bisa dilepas satu per satu. Peta dan jumlah kos langsung berubah.','Lepas filter Maks. 1 km, lalu lihat petanya.'],
detail:[3,'Detail kos','Sesuai dunia nyata','Semua biaya dibuka dari awal dengan istilah yang biasa dipakai anak kos: KM dalam, DP, sisa 2 kamar.','Geser ke Rincian biaya, lalu jadwalkan survei.'],
survei:[4,'Survei virtual','Mengenali, bukan mengingat','Daftar cek mengingatkan apa yang perlu dilihat, jadi Dinda tidak perlu menghafalnya.','Ketuk Kamar mandi di daftar cek, atau geser gambarnya.'],
pesan:[5,'Pesan kamar','Mencegah kesalahan','Kamar yang terisi berwarna abu-abu dan tidak bisa dipilih.','Ketuk kamar 2B yang terisi, lalu pilih 2A.'],
bayar:[6,'Bayar Aman','Status sistem terlihat','Tiga langkah ini menunjukkan posisi uang DP: dibayar, ditahan, lalu diteruskan setelah check-in.','Pilih Virtual account untuk melihat bantuan saat gagal, atau QRIS supaya langsung berhasil.'],
booking:[7,'Kode booking','Tampilan ringkas','Isinya hanya yang dibutuhkan saat tiba di kos: kode, kamar, tanggal masuk, dan sisa bayar.','Lihat pesanan ini dari sisi pemilik.'],
pemilik:[8,'Mode pemilik','Efisien dipakai','Bu Ratna menerima pesanan dengan satu ketukan, tanpa aplikasi lain.','Ketuk Terima pesanan.'],
gagal:[10,'Saat bayar gagal','Pulih dari kesalahan','Pesannya menjelaskan apa yang terjadi dan apa yang harus dilakukan. Setelah gagal dua kali, muncul tawaran chat CS.','Tekan Cek lagi.'],
bantuan:[11,'Pusat bantuan','Bantuan dan dokumentasi','Bisa dicari, dipilih per topik, dan panduannya tersimpan di ponsel.','Nyalakan Tanpa internet, lalu buka Panduan lengkap.'],
data:[0,'Data penyewa','Efisien dipakai','Datanya sudah terisi dari profil, jadi Dinda cukup memeriksa.','Tekan Lanjut bayar DP.'],
pano:[0,'Lihat 360 derajat','Sesuai dunia nyata','Seisi kamar bisa dilihat dengan menggeser layar, seperti menengok langsung di tempat.','Geser gambarnya ke kiri atau kanan.'],
panduan:[0,'Panduan lengkap','Bantuan dan dokumentasi','Ini jenis bantuan full explanation. Isinya tetap terbaca walaupun internet mati.','Demo selesai. Tekan Ulangi dari awal untuk mengulang.'],
fav:[0,'Favorit','Mengenali, bukan mengingat','Kos yang disimpan bisa dibandingkan berdampingan.','Ketuk Bandingkan.'],
chats:[0,'Chat','Konsistensi','Semua percakapan dengan pemilik kos ada di satu tempat.','Buka percakapan dengan Bu Ratna.'],
chat:[0,'Ruang chat','Efisien dipakai','Pertanyaan yang sering dipakai sudah disediakan, jadi Dinda tidak perlu mengetik.','Ketuk salah satu pertanyaan.'],
profil:[0,'Profil','Konsistensi','Pesanan, bantuan, tur, dan mode pemilik dikumpulkan di sini.','Buka Pusat bantuan.'],
notif:[0,'Notifikasi','Status sistem terlihat','Setiap perubahan pesanan dan survei dicatat di sini.','Tekan kembali untuk lanjut.'],
dkos:[0,'Data kos','Kendali pengguna','Bu Ratna mengubah status kamar sendiri, sehingga info kamar kosong selalu baru.','Ketuk satu kamar untuk mengubah statusnya.'],
oprofil:[0,'Profil pemilik','Konsistensi','Mode pemilik memakai susunan menu yang sama dengan mode pencari.','Kembali ke mode pencari.']};
const SUS=['Saya rasa saya akan sering memakai aplikasi ini.','Menurut saya aplikasi ini terlalu rumit.','Menurut saya aplikasi ini mudah dipakai.','Saya butuh bantuan orang lain untuk bisa memakai aplikasi ini.','Fitur-fitur di aplikasi ini menyatu dengan baik.','Ada terlalu banyak hal yang tidak konsisten di aplikasi ini.','Menurut saya kebanyakan orang akan cepat paham cara memakai aplikasi ini.','Aplikasi ini merepotkan saat dipakai.','Saya merasa yakin saat memakai aplikasi ini.','Saya perlu belajar banyak hal dulu sebelum bisa memakai aplikasi ini.'];
