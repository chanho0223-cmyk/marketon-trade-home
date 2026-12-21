#!/usr/bin/env python3
"""마켓온 트레이드 정적 사이트 검증 (Playwright + 로컬 HTTP 서버).

확인 항목
  - 콘솔 에러 0건 / 페이지 예외 0건 / 요청 실패 0건
  - 이미지·아이콘·매니페스트 로드 100%
  - 가로 넘침 없음 (1440 / 390 / 360 / 768)
  - tel: · sms: 링크 정상
  - 섹션 앵커 연결, 모바일 하단 액션바 노출
  - 모바일 시작 화면 표시 → 1.2초 뒤 사라짐
  - PC·모바일 스크린샷 저장

실행: python3 scripts/verify.py
"""
import json
import threading
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT.parent / "work"
PORT = 8123
BASE = f"http://127.0.0.1:{PORT}/"

ICONS = [
    "assets/img/icon-192.png",
    "assets/img/icon-512.png",
    "assets/img/icon-maskable-512.png",
    "assets/img/icon-180.png",
    "assets/img/favicon.png",
]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):  # 서버 로그 끄기
        pass


def serve() -> ThreadingHTTPServer:
    handler = partial(QuietHandler, directory=str(ROOT))
    httpd = ThreadingHTTPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def new_page(browser, width, height):
    ctx = browser.new_context(
        viewport={"width": width, "height": height},
        device_scale_factor=1,
        locale="ko-KR",
        timezone_id="Asia/Seoul",
        is_mobile=width <= 500,
        has_touch=width <= 500,
    )
    page = ctx.new_page()
    errors = []
    page.on("console", lambda m: errors.append(f"console:{m.type}:{m.text}") if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append(f"pageerror:{e}"))
    page.on("requestfailed", lambda r: errors.append(f"requestfailed:{r.url}:{r.failure}"))
    return ctx, page, errors


def audit(page, errors, width, height, label, shots):
    report = {"label": label, "viewport": f"{width}x{height}"}
    page.wait_for_timeout(1900)  # 시작 화면(1.2s) + 페이드아웃

    report["title"] = page.title()
    report["console_and_network_errors"] = errors

    report["overflow"] = page.evaluate(
        """() => {
            const de = document.documentElement;
            const wide = [...document.querySelectorAll('body *')]
              .filter(el => {
                const r = el.getBoundingClientRect();
                return r.width > 0 && (r.right > window.innerWidth + 1 || r.left < -1);
              })
              .slice(0, 6)
              .map(el => el.className || el.tagName);
            return {scrollWidth: de.scrollWidth, innerWidth: window.innerWidth,
                    bodyScrollWidth: document.body.scrollWidth, offenders: wide};
        }"""
    )

    report["images"] = page.evaluate(
        """() => {
            const imgs = [...document.images];
            return {
              total: imgs.length,
              broken: imgs.filter(i => !i.complete || i.naturalWidth === 0).map(i => i.currentSrc || i.src),
              detail: imgs.map(i => ({src: i.getAttribute('src'), w: i.naturalWidth, h: i.naturalHeight}))
            };
        }"""
    )

    report["links"] = page.evaluate(
        """() => {
            const all = [...document.querySelectorAll('a[href^="tel:"], a[href^="sms:"]')];
            return {
              tel: all.filter(a => a.href.startsWith('tel:')).map(a => a.getAttribute('href')),
              sms: all.filter(a => a.href.startsWith('sms:')).map(a => a.getAttribute('href'))
            };
        }"""
    )

    report["history_button"] = page.evaluate(
        """() => {
            const VIEWER = 'https://moaon-invest-viewer.vercel.app/login';
            return [...document.querySelectorAll('a.btn-history')].map(a => {
              const r = a.getBoundingClientRect();
              return {text: a.textContent.replace(/\\s+/g, ' ').trim(), href: a.href, target: a.target,
                      rel: a.rel, color: getComputedStyle(a).color,
                      w: Math.round(r.width), h: Math.round(r.height),
                      visible: r.width > 0 && r.height > 0 && getComputedStyle(a).visibility !== 'hidden',
                      hrefOk: a.href === VIEWER};
            });
        }"""
    )

    report["unified_button"] = page.evaluate(
        """() => {
            const UNIFIED = 'https://moaon-invest-viewer.vercel.app';
            const hero = document.querySelector('.hero-actions a.btn-unified');
            const note = document.querySelector('.unified-note');
            const all = [...document.querySelectorAll('a[href="' + UNIFIED + '"]')];
            const r = hero ? hero.getBoundingClientRect() : null;
            return {
              hero: hero ? {text: hero.textContent.replace(/\\s+/g, ' ').trim(),
                            href: hero.getAttribute('href'),
                            w: Math.round(r.width), h: Math.round(r.height),
                            visible: r.width > 0 && r.height > 0} : null,
              note: note ? note.textContent.replace(/\\s+/g, ' ').trim() : null,
              total_links_to_unified: all.length
            };
        }"""
    )

    report["cafe_links"] = page.evaluate(
        """() => {
            const CAFE = 'https://cafe.naver.com/marketontrade';
            return [...document.querySelectorAll('a[href^="https://cafe.naver.com/marketontrade"]')].map(a => {
              const r = a.getBoundingClientRect();
              return {text: a.textContent.replace(/\\s+/g, ' ').trim(), href: a.href,
                      target: a.target, rel: a.rel,
                      w: Math.round(r.width), h: Math.round(r.height),
                      visible: r.width > 0 && r.height > 0 && getComputedStyle(a).visibility !== 'hidden',
                      hrefOk: a.href === CAFE};
            });
        }"""
    )

    report["anchors"] = page.evaluate(
        """() => [...document.querySelectorAll('a[href^="#"]')]
            .map(a => a.getAttribute('href'))
            .filter((v, i, arr) => arr.indexOf(v) === i)
            .map(h => ({href: h, exists: h === '#' || !!document.querySelector(h)}))"""
    )

    report["sections"] = page.evaluate(
        """() => ['features','markets','viewer','pricing','notice'].map(id => {
            const el = document.getElementById(id);
            if (!el) return {id, found: false};
            const r = el.getBoundingClientRect();
            return {id, found: true, top: Math.round(r.top + window.scrollY), height: Math.round(r.height)};
        })"""
    )

    report["mobile_bar"] = page.evaluate(
        """() => {
            const bar = document.querySelector('.mobile-bar');
            if (!bar) return {found: false};
            const st = getComputedStyle(bar);
            const r = bar.getBoundingClientRect();
            return {found: true, display: st.display, position: st.position,
                    bottom: Math.round(window.innerHeight - r.bottom), height: Math.round(r.height),
                    visible: r.height > 0 && st.visibility !== 'hidden'};
        }"""
    )

    report["pwa"] = page.evaluate(
        """async () => {
            const link = document.querySelector('link[rel=manifest]');
            const res = await fetch(link.href);
            const m = await res.json();
            const icons = await Promise.all(m.icons.map(async i => {
              const r = await fetch(new URL(i.src, link.href));
              return {src: i.src, status: r.status, purpose: i.purpose, sizes: i.sizes};
            }));
            return {status: res.status, name: m.name, short_name: m.short_name, start_url: m.start_url,
                    display: m.display, theme: m.theme_color, background: m.background_color, icons};
        }"""
    )

    report["sw"] = page.evaluate(
        """async () => {
            if (!('serviceWorker' in navigator)) return {supported: false};
            const reg = await navigator.serviceWorker.getRegistration();
            return {supported: true, scope: reg ? reg.scope : null,
                    active: !!(reg && reg.active)};
        }"""
    )

    shots_path = OUT / shots
    page.screenshot(path=str(shots_path), full_page=False)
    page.screenshot(path=str(OUT / shots.replace("preview", "full")), full_page=True)
    report["screenshot"] = str(shots_path)
    return report


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    httpd = serve()
    time.sleep(0.4)
    result = {"base": BASE, "checks": []}

    with sync_playwright() as p:
        browser = p.chromium.launch()

        # ---------------- PC ----------------
        ctx, page, errors = new_page(browser, 1440, 900)
        page.goto(BASE, wait_until="networkidle")
        result["checks"].append(
            audit(page, errors, 1440, 900, "desktop", "marketon-preview-desktop.png")
        )
        ctx.close()

        # ---------------- 모바일 ----------------
        ctx, page, errors = new_page(browser, 390, 844)
        page.goto(BASE, wait_until="domcontentloaded")
        splash_visible = page.is_visible("#splash")
        page.screenshot(path=str(OUT / "marketon-mobile-splash.png"))
        page.wait_for_timeout(1700)
        splash_after = page.is_visible("#splash")
        mobile = audit(page, errors, 390, 844, "mobile", "marketon-preview-mobile.png")
        mobile["splash"] = {"visible_on_load": splash_visible, "visible_after_1_7s": splash_after}

        # 메뉴 열기/닫기
        page.click("#menu-toggle")
        page.wait_for_timeout(300)
        mobile["menu_open"] = page.evaluate(
            """() => ({expanded: document.getElementById('menu-toggle').getAttribute('aria-expanded'),
                      navVisible: getComputedStyle(document.getElementById('main-nav')).visibility})"""
        )
        page.screenshot(path=str(OUT / "marketon-mobile-menu.png"))

        # 앵커 이동 확인
        page.click("#main-nav a[href='#markets']")
        page.wait_for_timeout(900)
        mobile["anchor_scroll"] = page.evaluate(
            """() => ({y: Math.round(window.scrollY),
                      marketsTop: Math.round(document.getElementById('markets').getBoundingClientRect().top)})"""
        )

        # 설치 안내 다이얼로그
        page.click("#install-btn")
        page.wait_for_timeout(300)
        mobile["install_dialog"] = page.evaluate(
            """() => { const d = document.getElementById('install-dialog');
                       return {open: d.open, visible: d.getBoundingClientRect().height > 0}; }"""
        )
        page.screenshot(path=str(OUT / "marketon-install-dialog.png"))
        page.click("#install-close")

        result["checks"].append(mobile)
        ctx.close()

        # ---------------- 좁은 화면 넘침 ----------------
        narrow = []
        for w, h in [(360, 800), (768, 900), (320, 700)]:
            ctx, page, errors = new_page(browser, w, h)
            page.goto(BASE, wait_until="networkidle")
            page.wait_for_timeout(1500)
            overflow = page.evaluate(
                "() => ({sw: document.documentElement.scrollWidth, iw: window.innerWidth})"
            )
            narrow.append({"w": w, "overflow": overflow, "errors": errors})
            ctx.close()
        result["narrow"] = narrow

        browser.close()

    httpd.shutdown()
    (OUT / "marketon-check.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
