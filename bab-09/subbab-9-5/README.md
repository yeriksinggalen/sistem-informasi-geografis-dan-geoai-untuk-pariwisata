# 9.5 Segmentasi citra dengan U-Net

Bab 09: Deep Learning dan Computer Vision Geospasial

Segmentasi memberi label pada setiap piksel sehingga bentuk objek dapat diukur. Subbab ini membahas jalur penyandian dan pemulihan pada U-Net, versi yang lebih ringan atau pralatih, serta penerapannya untuk jalan, genangan, dan tajuk pohon.

![Bentuk U dengan tiga penyandi di sisi kiri yang menurunkan resolusi, bottleneck di dasar, dan tiga pemulih di sisi kanan sampai masker kelas per piksel. Skip connection menghubungkan setiap penyandi dengan pasangannya.](Gambar-9-5.png)

Gambar 9.5 Arsitektur U-Net untuk segmentasi citra. Sumber: Sintesis hasil telaah literatur, dielaborasi oleh penulis.

Studi kasus bab ini: [9.8 Deteksi bangunan di sekitar kawasan Malioboro](../subbab-9-8/)

## Referensi ilmiah

- Alam, M., Wang, J.-F., Cong, G., Lv, Y., & Chen, Y. (2021). Convolutional neural network for the semantic segmentation of remote sensing images. Mobile Networks and Applications, 26, 200–215. <https://doi.org/10.1007/s11036-020-01703-3>
- Clark, A., Phinn, S., & Scarth, P. (2023). Optimised U-Net for land use–land cover classification using aerial photography. PFG – Journal of Photogrammetry, Remote Sensing and Geoinformation Science, 91, 125–147. <https://doi.org/10.1007/s41064-023-00233-3>
- Freudenberg, M., Magdon, P., & Nölke, N. (2022). Individual tree crown delineation in high-resolution remote sensing images based on U-Net. Neural Computing and Applications, 34, 22197–22207. <https://doi.org/10.1007/s00521-022-07640-4>
- Ghosh, B., Garg, S., Motagh, M., & Martinis, S. (2024). Automatic flood detection from Sentinel-1 data using a nested UNet model and a NASA benchmark dataset. PFG – Journal of Photogrammetry, Remote Sensing and Geoinformation Science, 92, 1–18. <https://doi.org/10.1007/s41064-024-00275-1>
- Kong, J., & Zhang, Y. (2023). DU-Net-Cloud: A smart cloud-edge application with an attention mechanism and U-Net for remote sensing images and processing. Journal of Cloud Computing, 12, 25. <https://doi.org/10.1186/s13677-023-00403-z>
- Lv, Y., Yu, Z., Yin, Z., & Qin, J. (2025). Remote sensing image road segmentation based on conditions perceived 3D UX-Net. Journal of the Indian Society of Remote Sensing, 53, 4005–4015. <https://doi.org/10.1007/s12524-025-02158-3>
- Zhang, H., Jiang, Z., Zheng, G., & Yao, X. (2023). Semantic segmentation of high-resolution remote sensing images with improved U-Net based on transfer learning. International Journal of Computational Intelligence Systems, 16, 181. <https://doi.org/10.1007/s44196-023-00364-w>
- Zhang, J., Li, X., Li, L., Sun, P., Su, X., Hu, T., & Chen, F. (2020). Lightweight U-Net for cloud detection of visible and thermal infrared remote sensing images. Optical and Quantum Electronics, 52, 397. <https://doi.org/10.1007/s11082-020-02500-8>

Teks lengkap artikel tidak disertakan di repositori ini.
