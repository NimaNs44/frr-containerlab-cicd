import json
import subprocess


def run_vtysh(container: str, command: str) -> str:
    """اجرای دستور vtysh داخل کانتینر FRR و برگرداندن خروجی متنی"""
    result = subprocess.run(
        ["docker", "exec", container, "vtysh", "-c", command],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout


def test_ospf_neighbor_full():
    """تست ۱: آیا همسایگی OSPF بین r1 و r2 در وضعیت Full است؟"""
    output = run_vtysh("clab-first-lab-r1", "show ip ospf neighbor json")
    data = json.loads(output)

    neighbors = data.get("neighbors", {})
    assert "2.2.2.2" in neighbors, "همسایه 2.2.2.2 در جدول OSPF پیدا نشد!"

    state = neighbors["2.2.2.2"][0].get("converged", "")
    assert "Full" in state, f"وضعیت همسایگی Full نیست! وضعیت فعلی: {state}"


def test_ospf_route_learned():
    """تست ۲: آیا مسیر 2.2.2.2/32 از طریق OSPF یاد گرفته شده؟"""
    output = run_vtysh("clab-first-lab-r1", "show ip route 2.2.2.2/32 json")
    data = json.loads(output)

    assert "2.2.2.2/32" in data, "مسیر 2.2.2.2/32 در جدول مسیریابی وجود ندارد!"
    protocol = data["2.2.2.2/32"][0].get("protocol", "")
    assert protocol == "ospf", f"مسیر از طریق OSPF یاد گرفته نشده! پروتکل: {protocol}"


def test_loopback_ping():
    """تست ۳: آیا ارتباط end-to-end (پینگ) بین لوپ‌بک‌ها برقرار است؟"""
    result = subprocess.run(
        ["docker", "exec", "clab-first-lab-r1", "ping", "-c", "3", "-W", "1", "2.2.2.2"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, f"پینگ ناموفق بود!\n{result.stdout}\n{result.stderr}"
    assert "0% packet loss" in result.stdout, f"پکت‌لاس وجود دارد:\n{result.stdout}"
