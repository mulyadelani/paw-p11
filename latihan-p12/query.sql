-- 2. Tambahkan diri sendiri ke tabel mahasiswa
INSERT INTO mahasiswa (nim, nama)
VALUES ('123140019', 'Mulya Delani');

-- Ambil 3 mata kuliah di semester 3
INSERT INTO krs (mahasiswa_id, matkul_id, semester) VALUES
(3, 1, 3),
(3, 2, 3),
(3, 3, 3);

-- 3. Query KRS lengkap semester 3 dengan JOIN tiga tabel
SELECT m.nim, m.nama AS mahasiswa, k.kode, k.nama AS matkul, k.sks, krs.semester
FROM krs
JOIN mahasiswa m ON m.id = krs.mahasiswa_id
JOIN matkul k ON k.id = krs.matkul_id
WHERE krs.semester = 3;

-- 4. Query total SKS per mahasiswa yang di atas 6 (GROUP BY & HAVING)
SELECT m.nim, m.nama, SUM(k.sks) AS total_sks
FROM krs
JOIN mahasiswa m ON m.id = krs.mahasiswa_id
JOIN matkul k ON k.id = krs.matkul_id
GROUP BY m.id, m.nim, m.nama
HAVING SUM(k.sks) > 6;