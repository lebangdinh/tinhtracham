#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Đẩy tool + dữ liệu mới lên GitHub repo tinhtracham (lebangdinh).

Máy shop quét dữ liệu (thứ 2 + thứ 6 07:30, hoặc chạy tay) rồi script này đẩy lên GitHub Pages
để nhân viên mở link dùng chung. GitHub không tự quét được các web bán hàng.
Lần đầu: bấm đúp day-len-github.bat, đăng nhập GitHub khi Git hỏi
(Git Credential Manager mở trình duyệt). Sau đó mỗi lần đồng bộ,
sync.py tự gọi script này nếu github-config.json có autoPush=true.
Chỉ đẩy file tool + bản dữ liệu web rút gọn (data-web.json/data.js,
webdata.py nén từ data.json đầy đủ); KHÔNG đẩy data.json đầy đủ
(~445 MB, vượt giới hạn 100 MB/file của GitHub), device-id.txt/log/test.
"""
import argparse, json, os, shutil, stat, subprocess, sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONFIG = HERE / "github-config.json"
DEFAULTS = {"owner": "lebangdinh", "repo": "tinhtracham", "branch": "main",
            "autoPush": True}
FILES = ["index.html", "data.js", "data-web.json", "sync.py", "webdata.py",
         "server.py", "giu_may_thuc.py", "giu-may-luon-thuc.bat",
         "sw.js", "manifest.webmanifest", "icon-192.png", "icon-512.png", "chay-dong-bo.bat",
         "chay-may-chu.bat", "dong-bo-tu-dong.bat", "cai-lich-dong-bo.bat",
         "cai-lich-dong-bo.ps1", "xoa-lich-dong-bo.bat",
         "day-len-github.py", "day-len-github.bat",
         "HUONG-DAN-CAI-DAT.md", "README.md", "seeds.json",
         "thay-doi-gan-nhat.md"]


def run(cmd, cwd=None):
    print("+", " ".join(cmd))
    r = subprocess.run(cmd, cwd=cwd, text=True, encoding="utf-8",
                       errors="replace")
    return r.returncode


def load_config(setup=False):
    cfg = dict(DEFAULTS)
    if CONFIG.exists():
        try:
            cfg.update(json.loads(CONFIG.read_text(encoding="utf-8")))
        except Exception:
            pass
    if setup:
        cfg["autoPush"] = True
        CONFIG.write_text(json.dumps(cfg, ensure_ascii=False, indent=2),
                          encoding="utf-8")
        print(f"Đã bật tự đẩy GitHub sau mỗi lần đồng bộ ({CONFIG.name}).")
    return cfg


def remote_has_branch(url, branch):
    r = subprocess.run(["git", "ls-remote", "--heads", url, branch],
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    return bool(r.stdout.strip())


def _chmod_writable(path):
    """Bỏ thuộc tính chỉ đọc (Git trên Windows hay đặt cho .git/objects)."""
    try:
        os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
    except OSError:
        pass


def _rmtree_retry(func, path, _exc):
    # Callback của shutil.rmtree (onexc ở Python 3.12+, onerror cũ hơn):
    # file .git/objects chỉ đọc khiến Windows báo WinError 5 khi xóa.
    # Bỏ chỉ đọc cho file và thư mục chứa nó rồi thử lại đúng thao tác.
    _chmod_writable(path)
    _chmod_writable(os.path.dirname(path))
    func(path)


def remove_old_clone(repo_dir):
    """Xóa bản clone cũ; không xóa được thì đổi tên sang một bên.

    Trả về True nếu thư mục github-repo đã trống chỗ để clone sạch.
    Chỉ đụng vào thư mục clone do script tạo, không đụng dữ liệu/tool.
    """
    if not repo_dir.exists():
        return True
    try:
        if sys.version_info >= (3, 12):
            shutil.rmtree(repo_dir, onexc=_rmtree_retry)
        else:
            shutil.rmtree(repo_dir, onerror=_rmtree_retry)
        return True
    except OSError:
        pass
    # Vẫn không xóa được (file đang bị chương trình khác giữ chẳng hạn):
    # đổi tên thư mục cũ sang một bên rồi clone sạch vào chỗ cũ.
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    aside = repo_dir.with_name(f"{repo_dir.name}-cu-{stamp}")
    n = 1
    while aside.exists():
        n += 1
        aside = repo_dir.with_name(f"{repo_dir.name}-cu-{stamp}-{n}")
    try:
        repo_dir.rename(aside)
        print(f"Chưa xóa được bản clone cũ nên đã đổi tên thành "
              f"{aside.name} (anh xóa tay thư mục đó sau cũng được).")
        return True
    except OSError as e:
        print(f"Chưa dọn được bản clone cũ ({e}). Anh đóng các cửa sổ "
              f"đang mở thư mục {repo_dir.name} rồi chạy lại nhé; "
              "dữ liệu trên máy shop giữ nguyên.")
        return False


def safe_unlink(path):
    if path.exists():
        _chmod_writable(path)
        path.unlink()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--setup", action="store_true",
                    help="bật autoPush rồi đẩy ngay")
    ap.add_argument("--auto", action="store_true",
                    help="chạy tự động sau đồng bộ (lỗi không chặn tool)")
    a = ap.parse_args()
    cfg = load_config(setup=a.setup)
    if a.auto and not cfg.get("autoPush"):
        print("Chưa bật tự đẩy GitHub (bấm đúp day-len-github.bat 1 lần).")
        return 0
    if not shutil.which("git"):
        print("Máy chưa có Git. Anh cài Git for Windows tại "
              "https://git-scm.com/download/win rồi bấm đúp "
              "day-len-github.bat lại nhé.")
        return 0 if a.auto else 1
    # Nén dữ liệu trước: tạo/cập nhật data-web.json + data.js rút gọn
    # từ data.json đầy đủ hiện có, anh không phải quét lại.
    try:
        from webdata import ensure_web_files
        web = ensure_web_files(HERE)
        if web:
            print(f"Bản dữ liệu web rút gọn: {web[2] / 1048576:.1f} MB "
                  f"(giới hạn GitHub 100 MB/file).")
        else:
            print("Chưa có data.json — đẩy tool trước, đồng bộ xong sẽ "
                  "tự đẩy dữ liệu.")
    except Exception as e:
        print(f"Chưa nén được dữ liệu ({e}); dữ liệu máy shop giữ nguyên.")
        return 0 if a.auto else 1
    url = f"https://github.com/{cfg['owner']}/{cfg['repo']}.git"
    repo_dir = HERE / "github-repo"
    if (repo_dir / ".git").exists() and not remote_has_branch(url, cfg["branch"]):
        # Repo trên GitHub còn trống nhưng bản clone trên máy đã có commit
        # cũ (lần đẩy trước bị từ chối vì data.json/data.js 445 MB nằm
        # trong lịch sử commit). Đẩy tiếp sẽ vẫn bị từ chối dù đã xóa
        # file, nên tải lại bản clone sạch. Chỉ xóa thư mục github-repo
        # do script tạo; dữ liệu/tool ở thư mục chính giữ nguyên.
        print("Repo GitHub còn trống, bản clone cũ chứa commit file lớn "
              "đã bị từ chối — tải lại bản clone sạch...")
        if not remove_old_clone(repo_dir):
            return 0 if a.auto else 1
    if repo_dir.exists() and not (repo_dir / ".git").exists() \
            and any(repo_dir.iterdir()):
        # Thư mục clone dở dang/không phải repo Git: dọn để clone lại,
        # tránh git clone báo thư mục đích đã có file.
        if not remove_old_clone(repo_dir):
            return 0 if a.auto else 1
    if not (repo_dir / ".git").exists():
        print(f"Đang tải repo {url} về thư mục github-repo...")
        print("Nếu Git hỏi đăng nhập, anh đăng nhập GitHub của anh nhé. "
              f"Repo {cfg['repo']} cần được tạo trước trên github.com "
              "(Public, không cần README).")
        if run(["git", "clone", url, str(repo_dir)]) != 0:
            print("Chưa tải được repo. Anh kiểm tra: đã tạo repo "
                  f"{cfg['owner']}/{cfg['repo']} chưa, đã đăng nhập "
                  "GitHub chưa, rồi chạy lại.")
            return 0 if a.auto else 1
    else:
        run(["git", "pull", "--rebase", "origin", cfg["branch"]],
            cwd=repo_dir)
    # Repo trống mới clone có thể đang ở nhánh master tùy cấu hình Git
    # trên máy; chốt đúng nhánh đích trước khi commit/push.
    run(["git", "checkout", "-B", cfg["branch"]], cwd=repo_dir)
    for name in FILES:
        src = HERE / name
        if src.exists():
            dst = repo_dir / name
            if dst.exists():
                _chmod_writable(dst)
            shutil.copy2(src, dst)
    # Không bao giờ đẩy bản đầy đủ/file riêng của máy shop.
    for name in ("data.json", "device-id.txt"):
        safe_unlink(repo_dir / name)
    if (repo_dir / ".gitignore").exists():
        _chmod_writable(repo_dir / ".gitignore")
    (repo_dir / ".gitignore").write_text(
        "data.json\ndevice-id.txt\n*.log\ntest-*.json\nprobe-*.json\n",
        encoding="utf-8")
    (repo_dir / ".nojekyll").write_text("", encoding="utf-8")
    big = [(f.name, f.stat().st_size) for f in repo_dir.iterdir()
           if f.is_file() and f.stat().st_size > 95 * 1048576]
    if big:
        for name, size in big:
            print(f"File {name} tới {size / 1048576:.1f} MB, vượt giới hạn "
                  "GitHub — chưa đẩy. Anh chụp màn hình gửi em nhé.")
        return 0 if a.auto else 1
    wf = HERE / ".github" / "workflows" / "sync.yml"
    if wf.exists():
        dst = repo_dir / ".github" / "workflows"
        dst.mkdir(parents=True, exist_ok=True)
        shutil.copy2(wf, dst / "sync.yml")
    run(["git", "add", "-A"], cwd=repo_dir)
    if subprocess.run(["git", "diff", "--cached", "--quiet"],
                      cwd=repo_dir).returncode == 0:
        print("GitHub đã là bản mới nhất, không có gì để đẩy.")
        return 0
    msg = "Cap nhat tool + data tra gop " + datetime.now().strftime(
        "%d/%m/%Y %H:%M")
    if run(["git", "-c", "user.name=lebangdinh",
            "-c", "user.email=lebangdinh@users.noreply.github.com",
            "commit", "-m", msg], cwd=repo_dir) != 0:
        return 0 if a.auto else 1
    if run(["git", "push", "origin", cfg["branch"]], cwd=repo_dir) != 0:
        print("Đẩy lên GitHub chưa thành công. Anh xem dòng lỗi phía trên "
              "(đăng nhập/quyền/mạng). Dữ liệu trên máy shop vẫn dùng "
              "bình thường.")
        return 0 if a.auto else 1
    print("Đã đẩy lên GitHub xong!")
    print(f"Link cho nhân viên (sau khi bật Pages 1 lần): "
          f"https://{cfg['owner']}.github.io/{cfg['repo']}/")
    print("Bật Pages: vào repo trên github.com -> Settings -> Pages -> "
          "Branch: main, thư mục / (root) -> Save.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
