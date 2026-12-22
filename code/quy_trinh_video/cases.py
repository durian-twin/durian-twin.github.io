"""Khai báo 3 ca quay video quá trình: tệp nguồn nào cho bước nào (đường dẫn tương đối từ gốc dự án)."""
SIM = "work/sim_unity/bo2/app"
S1 = f"{SIM}/cay1_dao_nang_sang_12fps"
T1 = f"{SIM}/tmp/sim_cay1_dao_nang_sang_12fps"
FA = f"{S1}/build/fruit_attach/sim_cay1_dao_nang_sang_12fps_qua"

CASES = {
    "1": dict(
        out="process_1_cay_that_co_qua.mp4", ten="Cây thật có quả · video 21", loai="that_co_qua",
        frames="twin/data/trees/v21/frames/m_f_%04d.jpg", n_frames=233, fps=6.0, dur=38.83,
        video="videos/Device 1/21.MOV",
        sam3="work/det/sam3_video.npz", sam3_log="work/det/sam3.log",
        pi4="work/recon/pi4_stream.npz", ref="work/recon/pi4.npz", keyjson="work/recon/pi4_stream.frames.json",
        fused="work/fused/pi4_stream/fruits.json", twin="twin/data/trees/v21/twin.json",
        cloud="twin/data/trees/v21/cloud.ply", fused_log="work/fused_stream.log",
        gallery=[f"work/count/gallery/fruit_{i}.jpg" for i in range(1, 9)], k_mau=68,   # khung mẫu không có người đứng nền
    ),
    "2": dict(
        out="process_2_cay_gia_lap_co_qua.mp4", ten="Cây giả lập (Unity) có quả", loai="gia_lap_co_qua",
        frames=f"{SIM}/trees/sim_cay1_dao_nang_sang_12fps/frames/m_f_%04d.jpg", n_frames=100, fps=2.21, dur=45.17,
        video="work/sim_unity/bo2/quay/cay1_dao_nang_sang_12fps/video.mp4",
        sam3=f"{T1}/outer/sam3.npz",
        pi4=f"{T1}/outer/pi4_stream.npz", ref=None, keyjson=f"{T1}/outer/pi4_stream.frames.json",
        fused=f"{T1}/outer_fruit/fused/fruits.json", twin=f"{FA}/twin.json", cloud=f"{FA}/cloud.ply",
        cham=f"{S1}/cham.json", thoi_gian=f"{S1}/thoi_gian.json", qua_jpg=f"{S1}/qua.jpg", qua_that_jpg=f"{S1}/qua_that.jpg",
        phan_tich=f"{S1}/phan_tich_qua.json",
    ),
    "3": dict(
        out="process_3_cay_khong_qua.mp4", ten="Cây thật không quả · Cây 3 (vườn 29/11)", loai="that_khong_qua",
        frames="twin/data/trees/t03_20261129_full/frames/m_f_%04d.jpg", n_frames=240, fps=3.97, dur=60.41,
        video="videos/Trees/tree-03_durian-mature/T03_090948_xiaomi_walk-around.mp4",
        sam3=None, sam3_log="work/trees_build/t03/fruit.log", pi4_log="work/trees_build/t03/pi4.log",
        twin="twin/data/trees/t03_20261129_full/twin.json", cloud="twin/data/trees/t03_20261129_full/cloud.ply",
        merge_log="work/trees_build/t03/merge.log", twin0_log="work/trees_build/t03/twin0.log",
        frames_json="twin/data/trees/t03_20261129_full/frames.json",
    ),
}
