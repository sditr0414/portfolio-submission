#!/usr/bin/env python3
"""Control-design slides and wording pass for the submission decks.

build_submission.py calls apply(variant, A) after it has prepared the reduced slides.
apply() adds the control-logic slides (command path, pose recalculation, simulation, firmware
tasks, trajectory, walking-aid decision flow, knock-study flowchart), fixes the slide order,
turns the remaining '~습니다' endings into noun endings and unifies terms and emphasis.
Figures are inline SVG drawn by the helpers below; no image files are generated.
"""
import re, html

INK, SUB, ACC, LINE, TINT, DEEP, WARN = "#203b52", "#4a5d70", "#315e80", "#7593ab", "#eaf1f8", "#18344d", "#a4472f"
esc = html.escape

def box(x, y, w, h, title, subs=(), fill="#fff", stroke=LINE, tsize=16, bold=True, tcolor=INK):
    out = ['<rect x="%d" y="%d" width="%d" height="%d" rx="3" fill="%s" stroke="%s" stroke-width="1.6"/>' % (x, y, w, h, fill, stroke)]
    n = len(subs); lh = 17
    ty = y + h / 2 - (n * lh) / 2 + 5
    out.append('<text x="%d" y="%.1f" font-size="%d" %sfill="%s" text-anchor="middle">%s</text>' % (x + w / 2, ty, tsize, 'font-weight="700" ' if bold else "", tcolor, esc(title)))
    for i, s in enumerate(subs):
        out.append('<text x="%d" y="%.1f" font-size="14.5" fill="%s" text-anchor="middle">%s</text>' % (x + w / 2, ty + 18 + i * lh, SUB, esc(s)))
    return "".join(out)

def arrow(x1, y1, x2, y2, label="", color=ACC, dash=False, lx=None, ly=None, anchor="middle", lsize=14, lcolor=None, elbow="hvh"):
    # 직각으로 꺾이는 가는 선 + 열린 화살촉
    if x1 == x2 or y1 == y2: d = "M%d %dL%d %d" % (x1, y1, x2, y2)
    else:
        mx = (x1 + x2) / 2
        d = "M%d %dH%dV%d" % (x1, y1, x2, y2) if elbow == "hv" else "M%d %dH%.1fV%dH%d" % (x1, y1, mx, y2, x2)
    out = '<path d="%s" fill="none" stroke="%s" stroke-width="1.6" stroke-linejoin="round" %smarker-end="url(#ah%s)"/>' % (d, color, 'stroke-dasharray="5 4" ' if dash else "", "w" if color == WARN else "")
    if label:
        if lx is None: lx = (x1 + x2) / 2
        if ly is None: ly = (y1 + y2) / 2 - 6
        for i, l in enumerate(label.split("\n")):
            out += '<text x="%.1f" y="%.1f" font-size="%s" fill="%s" text-anchor="%s">%s</text>' % (lx, ly + i * 15, lsize, lcolor or SUB, anchor, esc(l))
    return out

def text(x, y, s, size=13, color=SUB, anchor="middle", bold=False):
    return '<text x="%d" y="%d" font-size="%s" %sfill="%s" text-anchor="%s">%s</text>' % (x, y, size, 'font-weight="700" ' if bold else "", color, anchor, esc(s))

DEFS = ('<defs><marker id="ah" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto-start-reverse"><path d="M1.5 1.5L8.5 5L1.5 8.5" fill="none" stroke="%s" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></marker>'
        '<marker id="ahw" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto-start-reverse"><path d="M1.5 1.5L8.5 5L1.5 8.5" fill="none" stroke="%s" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>') % (ACC, WARN)

_svg_n = [0]
def svg(w, h, label, body):
    _svg_n[0] += 1
    p = "pv%d-ah" % _svg_n[0]
    inner = (DEFS + body).replace('id="ah', 'id="' + p).replace("url(#ah", "url(#" + p)
    return '<svg viewBox="0 0 %d %d" role="img" aria-label="%s">%s</svg>' % (w, h, esc(label), inner)

# ---------- 그림 1: 관제 명령이 모터까지 가는 구조 ----------
g = ""
g += text(8, 22, "관제 PC", 14, ACC, "start", True)
g += box(8, 32, 166, 50, "관제 화면 (WPF)")
g += box(8, 124, 166, 62, "Ubuntu 중계", ["ROS2 Action 클라이언트"])
g += arrow(91, 82, 91, 122)
g += '<rect x="200" y="32" width="432" height="270" rx="4" fill="%s" stroke="%s" stroke-width="1.2" stroke-dasharray="6 4"/>' % (TINT, LINE)
g += text(212, 52, "Raspberry Pi 5", 14, ACC, "start", True)
g += box(218, 64, 180, 58, "액션 서버", ["/arm2/data · /arm3/data"])
g += arrow(174, 150, 216, 98)
g += text(91, 210, "ROS2 Action으로 요청", 13.5, ACC, "middle", True)
g += box(218, 158, 180, 58, "실행기", ["작업 순서 · 검사 · 재시도"])
g += arrow(308, 122, 308, 156, "실행 · 정지 신호", lx=316, ly=144, anchor="start", lsize=14)
g += box(440, 79, 176, 50, "조립 팔 제어", ["역기구학 · 모터 제어"])
g += box(440, 162, 176, 50, "적재 팔 제어", ["역기구학 · 모터 제어"])
g += box(440, 245, 176, 50, "리니어 제어", ["직선 이송 구동"])
# 실행기의 한 점에서 한 줄기로 나와, 점에서 세 곳으로 갈라진다
g += arrow(398, 187, 438, 104) + arrow(398, 187, 438, 187) + arrow(398, 187, 438, 270)
g += '<circle cx="418" cy="187" r="3.2" fill="%s"/>' % ACC
g += box(218, 250, 180, 40, "상단 카메라", tsize=15)
g += arrow(308, 248, 308, 218, "영상 입력", lx=316, ly=238, anchor="start", lsize=14)
FIG1 = svg(640, 312, "관제 화면에서 중계, ROS2 Action, Pi의 액션 서버와 실행기, 팔 제어까지의 연결", g)


K = lambda s: '<strong class="key">%s</strong>' % s

# ---------- 그림 4: 펌웨어 태스크 구조 ----------
g = ""
g += box(8, 24, 118, 44, "스마트폰 앱", tsize=15)
g += box(8, 128, 118, 58, "수신 태스크", ["5ms · 체크섬"], fill=TINT)
g += arrow(67, 68, 67, 126, "블루투스", lx=75, ly=102, anchor="start")
g += box(180, 62, 104, 38, "로봇팔 큐 (8칸)", tsize=14, bold=False)
g += box(180, 214, 104, 38, "주행 큐 (4칸)", tsize=14, bold=False)
g += arrow(126, 157, 178, 81) + arrow(126, 157, 178, 233)
g += box(336, 52, 140, 58, "로봇팔 태스크", ["궤적 20ms"], fill=TINT)
g += box(336, 204, 140, 58, "주행 태스크", ["20ms · 방향 PID"], fill=TINT)
g += arrow(284, 81, 334, 81) + arrow(284, 233, 334, 233)
g += box(524, 54, 108, 54, "서보 6개", ["PCA9685"], tsize=15)
g += box(524, 206, 108, 54, "DC 모터 4개", ["L298N"], tsize=15)
g += arrow(476, 81, 522, 81) + arrow(476, 233, 522, 233)
g += arrow(406, 110, 406, 202, "주행 잠금", color=WARN, lx=416, ly=162, anchor="start", lsize=14, lcolor=WARN)
g += box(180, 132, 104, 50, "IMU 태스크", ["20ms"], tsize=14)
g += arrow(284, 157, 366, 202, "", dash=True, elbow="hv")
g += box(8, 246, 118, 50, "상태 태스크", ["250ms"], tsize=14)
g += text(406, 292, "500ms 무명령 시 정지", 14, WARN, "middle", True)
FIG4 = svg(640, 312, "수신 태스크가 명령을 로봇팔 큐와 주행 큐로 나누고, 로봇팔 태스크가 동작 중에는 주행 태스크를 잠그는 구조", g)

# ---------- 그림 5: 궤적 생성 ----------
def quintic(u): return 10 * u**3 - 15 * u**4 + 6 * u**5
def dq(u): return 30 * u**2 - 60 * u**3 + 30 * u**4
g = ""
X0, X1, Y0, Y1 = 30, 340, 250, 50
g += '<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1.4"/><line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1.4"/>' % (X0, Y0, X1 + 8, Y0, LINE, X0, Y0, X0, Y1 - 12, LINE)
pts = " ".join("%.1f,%.1f" % (X0 + (X1 - X0) * i / 60, Y0 - (Y0 - Y1) * quintic(i / 60)) for i in range(61))
vel = " ".join("%.1f,%.1f" % (X0 + (X1 - X0) * i / 60, Y0 - (Y0 - Y1) * dq(i / 60) / 1.875 * 0.55) for i in range(61))
g += '<polyline points="%s" fill="none" stroke="%s" stroke-width="2.8"/><polyline points="%s" fill="none" stroke="%s" stroke-width="2" stroke-dasharray="5 4"/>' % (pts, ACC, vel, WARN)
for i in range(0, 61, 5):
    g += '<circle cx="%.1f" cy="%.1f" r="2.8" fill="%s"/>' % (X0 + (X1 - X0) * i / 60, Y0 - (Y0 - Y1) * quintic(i / 60), ACC)
g += text(X1 - 4, Y1 - 12, "각도", 18, ACC, "end", True) + text(185, 126, "속도", 18, WARN, "middle", True) + text(185, Y0 + 30, "20ms마다 한 점씩 계산", 17, SUB)
fl = ["목표 각도", "이동 시간 탐색", "속도·가속도·저크 검사", "5차 다항식 계수", "3점 보정", "PWM 출력"]
fx, fy = 386, 3
for i, t_ in enumerate(fl):
    g += box(fx, fy, 250, 36, t_, fill=TINT if t_ in ("이동 시간 탐색", "속도·가속도·저크 검사") else "#fff", tsize=18, bold=False)
    if i < len(fl) - 1: g += arrow(fx + 125, fy + 37, fx + 125, fy + 49)
    fy += 51
FIG5 = svg(640, 312, "5차 다항식 궤적의 각도와 속도 곡선, 그리고 이동 시간 탐색과 한계 검사, 3점 보정을 거쳐 PWM을 내는 흐름", g)


A_NAME, R_NAME = "비전 기반 로봇팔 조립·검사", "원격 물품 회수·운반 로봇"

def shell(sid, no, proj, name, cat, title, deck, body, cls="slide pv-slide"):
    return ('<article aria-labelledby="{sid}-title" class="{cls}" data-category="{cat}" data-project="{proj}" data-title="{name}" id="{sid}">'
            '<div class="slide-top"><span class="project-identity"><b aria-label="프로젝트 {no}" class="project-number">{no}</b><span>{name}</span><span class="category">{cat}</span></span></div>'
            '<header class="slide-header"><h2 id="{sid}-title">{title}</h2><p class="deck">{deck}</p></header>'
            '<div class="slide-body">{body}</div>'
            '<footer aria-label="페이지 정보" class="slide-footer"><span>{name}<span class="part-number">0 / 0</span></span><span class="slide-count">00 / 00</span></footer></article>').format(**locals())

def stack(secs):
    return '<div class="text-stack">' + "".join('<section data-step="%02d"><h3>%s</h3><p>%s</p></section>' % (i + 1, h, "<br/>".join(p)) for i, (h, p) in enumerate(secs)) + "</div>"

def fig_split(fig, cap, secs):
    return ('<div class="split system-layout s29-split pv-split"><figure class="system-figure figure-board"><div class="s29-board s29-pose pv-board">%s</div>'
            '<figcaption><b class="fig-no">그림 0. </b>%s</figcaption></figure>%s</div>') % (fig, cap, stack(secs))

# ---- 1) 다른 쪽과 같은 틀: 왼쪽 그림판(시연 사진 + 흐름), 오른쪽 설명 3항목 ----
g = ""
fl = [("카메라 측정", "지그 중심·각도"), ("좌표 변환", "픽셀 → mm"), ("목표 보정", "이동·회전 반영"), ("역기구학", "관절값 계산"), ("도착 판정", "실측값 확인")]
bw, gap, x0 = 112, 20, 0
for i, (t_, s_) in enumerate(fl):
    x_ = x0 + i * (bw + gap)
    g += box(x_ + 1, 4, bw - 2, 52, t_, [s_], fill=TINT if i >= 3 else "#fff", tsize=15.5)
    if i < len(fl) - 1: g += arrow(x_ + bw, 30, x_ + bw + gap - 2, 30)
FLOW = svg(640, 60, "카메라 측정, 좌표 변환, 목표 보정, 역기구학, 도착 판정의 순서", g)
POSE_BODY = ('<div class="split system-layout s29-split pv-split"><figure class="system-figure figure-board"><div class="s29-board s29-pose pv-board pv-poseboard"><div class="pose-photos">'
    '<figure><img alt="처음 지그 위치에 부품을 올려놓는 로봇팔" src="assets/images/opencv-pose-1.webp" width="636" height="636"/><span>처음 위치</span></figure>'
    '<figure><img alt="지그를 옮긴 뒤 부품을 올려놓는 로봇팔" src="assets/images/opencv-pose-2.webp" width="636" height="636"/><span>1차 이동</span></figure>'
    '<figure><img alt="지그를 다시 옮기고 돌린 뒤 부품을 올려놓는 로봇팔" src="assets/images/opencv-pose-3.webp" width="636" height="636"/><span>2차 이동</span></figure>'
    '</div>' + FLOW + '</div><figcaption><b class="fig-no">그림 0. </b>지그를 옮기고 돌려도 부품을 올려놓는 시연(위)과 관절 목표 계산 흐름(아래)</figcaption></figure>'
    + stack([("픽셀 → 로봇 좌표 변환", [K("체커보드로 보정") + "한 카메라 영상에서 지그의 실제 위치(mm) 계산", "여러 번 측정한 값이 일치할 때만 지그 위치로 확정"]),
             ("역기구학으로 관절값 재계산", ["지그 이동·회전만큼 집게 목표를 옮겨 수치 최적화로 풀이", "계산한 집게 위치가 목표와 " + K("3mm") + " 넘게 어긋나면 실행 거부"]),
             ("모터 실측값으로 도착 판정", ["실측 " + K("20틱(약 1.8°)") + " 이내 0.2초 유지 시 도착", "예상 이동 시간보다 " + K("5초") + " 넘게 걸리면 정지"])]) + "</div>")
S_POSE = shell("pv-pose", "01", "opencv", A_NAME, "VISION · ROBOT ARM", "지그 위치에 맞춰 관절 목표를 다시 계산",
               "지그를 옮기고 돌려도 저장한 동작이 이어지도록, 카메라로 잰 위치로 관절값을 다시 구하고 실측값으로 도착을 판정합니다", POSE_BODY)

# ---- 2) 명령 구조 + 통신 단절 (그림 1장으로 합침) ----
S_ARCH = shell("pv-arch", "01", "opencv", A_NAME, "VISION · ROBOT ARM", "관제 명령 전달과 통신 단절 처리",
               "관제 화면의 명령을 ROS2 Action으로 Pi 5에 전달하고, 연결이 끊기면 팔을 멈춘 뒤 결과를 다시 조회합니다",
               fig_split(FIG1, "관제 PC에서 Pi 5의 팔 제어까지의 명령 경로",
                [("ROS2 Action 요청과 상태 반환", ["명령과 요청 ID는 Goal, 진행 상태는 Feedback으로 전달", "상태는 " + K("IDLE·RUNNING·PAUSED·ERROR") + "로 구분"]),
                 ("접수·작업 순서·팔 제어 분리", [K("액션 서버") + "는 요청 접수와 상태 보고, " + K("실행기") + "는 작업 순서 관리", "Pi 5에서 조립 팔·적재 팔과 리니어를 함께 제어"]),
                 ("통신 단절 처리", [K("0.25초") + "마다 생존 신호 교환, " + K("3초") + " 무응답 시 팔 정지", "재연결 후 같은 요청 ID로 결과를 조회해 중복 실행 방지"])]))

# ---- 3) 펌웨어 태스크 구조 ----
S_FW = shell("pv-fw", "02", "robot", R_NAME, "MOBILE ROBOT", "펌웨어 태스크 구조와 주행 잠금",
             "FreeRTOS 태스크 5개로 수신·로봇팔·주행·IMU·상태를 나누고, 큐와 잠금으로 동작이 겹치지 않게 했습니다",
             fig_split(FIG4, "STM32F411 펌웨어의 태스크와 큐, 주행 잠금",
              [("태스크 5개 분리", ["수신 " + K("5ms") + ", 주행·로봇팔·IMU " + K("20ms") + ", 상태 " + K("250ms") + " 주기", "우선순위: 주행 &gt; 수신 &gt; 로봇팔 &gt; IMU &gt; 상태"]),
               ("16바이트 명령과 큐", ["명령을 로봇팔 큐(8칸)와 주행 큐(4칸)로 나눠 전달", "큐가 차면 " + K("가장 오래된 명령부터 폐기")]),
               ("주행 잠금과 타임아웃", ["로봇팔 이동·Flash 기록 중에는 주행 잠금", K("500ms") + " 무명령 시 정지, 비상정지는 즉시 출력 차단"])]))

# ---- 4) 궤적 생성 + 구동 문제 개선 표 ----
ROWS = [("관절의 급격한 움직임", "펄스폭이 한 번에 바뀌어 속도가 불연속", "<strong>5차 다항식 궤적</strong>을 20ms마다 계산해 적용"),
        ("관절 원점·가동 범위", "필요한 펄스값이 서보마다 다름", "<strong>−90°·0°·+90° 3점 보정</strong>으로 원점·리미트 설정"),
        ("부하가 걸릴 때의 떨림", "서보 단자 전압이 순간적으로 낮아짐", "전원 배선 점검, 커패시터 추가, 서보 교체로 <strong>떨림 감소</strong>"),
        ("고속 주행 시 방향 보정", "PWM이 최댓값에 닿아 PID 보정이 반영되지 않음", "<strong>최대 출력을 220 PWM으로 제한</strong>")]
TABLE = ('<div class="app-cases"><table class="issue-table three"><thead><tr><th scope="col">문제</th><th scope="col">원인</th><th scope="col">개선</th></tr></thead><tbody>'
         + "".join('<tr><th scope="row">%s</th><td class="why">%s</td><td>%s</td></tr>' % r for r in ROWS) + "</tbody></table></div>")
TRAJ_BODY = ('<div class="split system-layout s29-split pv-split pv-traj"><figure class="system-figure figure-board"><div class="s29-board s29-pose pv-board">%s</div>'
             '<figcaption><b class="fig-no">그림 0. </b>5차 다항식 궤적과 이동 시간 결정 흐름</figcaption></figure>%s</div>') % (FIG5, TABLE)
S_TRAJ = shell("pv-traj", "02", "robot", R_NAME, "MOBILE ROBOT", "서보 궤적 생성과 구동 문제 개선",
               "속도·가속도·저크 한계를 넘지 않는 이동 시간을 찾아 5차 다항식으로 움직이고, 구동 중 드러난 문제를 고쳤습니다", TRAJ_BODY)

# ---- 5) 시뮬레이션 (화면 두 장 + 설명 세 칸: '티칭 GUI와 관제 화면' 쪽과 같은 틀) ----
def cards(secs):
    return '<div class="text-stack gui-cards">' + "".join("<section><h3>%s</h3><p>%s</p></section>" % (h, "<br/>".join(p)) for h, p in secs) + "</div>"
SIM_BODY = ('<div class="sg gui-page"><div class="gui-shots">'
    '<figure class="figure-board"><img alt="MuJoCo 3D 장면에서 지그 이동에 따른 보정 자세를 확인하는 화면" decoding="async" src="assets/images/opencv-mujoco-latest.webp" width="977" height="787"/><figcaption><b class="fig-no">그림 0. </b>MuJoCo 3D 화면 · 보정 자세와 경로 확인</figcaption></figure>'
    '<figure class="figure-board"><img alt="Isaac Sim으로 구성한 창고와 조립대 전체 장면" decoding="async" src="assets/images/isaac-full-map.webp" width="1920" height="1080"/><figcaption><b class="fig-no">그림 0. </b>Isaac Sim 전체 장면 · 창고와 조립대</figcaption></figure></div>'
    + cards([("MuJoCo 자세·경로 미리보기", ["작업대·로봇팔·지그를 한 3D 장면에 구성", "<strong>보정 자세와 스텝 사이 경로를 실행 전에 확인</strong>"]),
             ("Isaac Sim 가상 작업대", ["관절 18개의 전체 공정 장면을 USD로 구성", "<strong>가상 학습 이미지 912장 생성</strong>"]),
             ("모방학습 환경 구성", ["시연 기록·학습 실행·모델 재생 프로그램 작성", "<strong>실물 사진에 맞춰 두 시뮬레이션의 외관 통일</strong>"])]) + "</div>")
S_SIM = shell("pv-sim", "01", "opencv", A_NAME, "VISION · ROBOT ARM", "MuJoCo와 Isaac Sim으로 동작과 장면을 미리 확인",
              "실물을 움직이기 전에 보정 자세와 경로를 시뮬레이션에서 확인하고, 가상 작업대에서 학습 데이터를 생성", SIM_BODY, cls="slide")

# ---- 6) 보행 보조 장치: 탐지 결과에서 음성 안내까지의 판단 흐름 ----
g = ""
g += box(6, 118, 118, 64, "카메라 영상", ["512×288"])
g += box(176, 52, 176, 64, "객체 탐지", ["YOLO26n · 최대 4fps"], fill=TINT)
g += box(176, 184, 176, 64, "지면 분할", ["YOLO26n-seg · 최대 3fps"], fill=TINT)
g += arrow(124, 150, 174, 84) + arrow(124, 150, 174, 216)
g += box(404, 118, 104, 64, "위험 판단", ["경로 · 접근"])
g += arrow(352, 84, 402, 150) + arrow(352, 216, 402, 150)
g += box(540, 118, 94, 64, "음성 안내", ["TTS"])
g += arrow(508, 150, 538, 150)
g += text(456, 212, "경로 진입 · 3프레임 연속", 14, WARN, "middle", True)
g += text(456, 232, "차량 접근 1.5초 · 1.18배", 14, WARN, "middle", True)
g += text(587, 212, "4초 내 반복 제한", 14, SUB, "middle")
FIGW = svg(640, 300, "카메라 영상을 객체 탐지와 지면 분할로 나눠 처리하고 위험을 판단해 음성으로 안내하는 흐름", g)
V_NAME = "AI 기반 보행 보조 장치"
S_WALK = shell("pv-walk", "02", "vision", V_NAME, "COMPUTER VISION", "탐지 결과에서 음성 안내까지의 판단 흐름",
               "객체 탐지와 지면 분할 결과를 합쳐 보행 경로의 위험을 판단하고 음성으로 안내",
               fig_split(FIGW, "영상 입력에서 음성 안내까지의 처리 흐름",
                [("탐지와 분할을 함께 실행", ["객체는 " + K("YOLO26n") + ", 지면은 " + K("YOLO26n-seg") + "로 처리", "입력 1920×1080 → 512×288, " + K("INT8 TFLite") + "로 변환"]),
                 ("보행 경로 위험 판단", ["박스 아랫변이 경로와 " + K("10%") + " 이상 겹치면 진입으로 판단", "장애물은 " + K("3프레임") + " 연속 확인 후 판정"]),
                 ("차량 접근과 알림", [K("1.5초") + " 동안 박스가 " + K("1.18배") + " 이상 커지면 접근으로 판단", "같은 알림은 " + K("4초") + " 안에 반복 제한"])]))

# ---- 7) 노크 위치 탐지: 발표자료의 실험 과정 순서도를 같은 그림체로 옮김 ----
g = ""
main = ["진동 데이터 추출", "데이터 전처리", "기계학습 모델 생성", "모델 정확도 검증"]
for i, m_ in enumerate(main):
    y_ = 14 + i * 74
    g += box(14, y_, 230, 48, m_, fill=TINT if i == 1 else "#fff", tsize=17)
    if i < 3: g += arrow(129, y_ + 48, 129, y_ + 72)
sub = ["하이패스 필터 적용", "데이터 평탄화", "주파수 영역 계산", "변수 추출 및 선별"]
g += '<rect x="330" y="8" width="296" height="286" rx="4" fill="none" stroke="%s" stroke-width="1.2" stroke-dasharray="6 4"/>' % LINE
g += text(344, 28, "전처리 단계", 14, ACC, "start", True)
for i, s_ in enumerate(sub):
    y_ = 40 + i * 62
    g += box(354, y_, 248, 40, s_, tsize=16, bold=False)
    if i < 3: g += arrow(478, y_ + 40, 478, y_ + 60)
g += arrow(244, 112, 328, 112, "", dash=True)
FIGK = svg(640, 304, "진동 데이터 추출, 데이터 전처리, 기계학습 모델 생성, 모델 정확도 검증의 순서와 전처리 네 단계", g)
T_NAME = "노크 위치 탐지 연구"
S_KNOCK = shell("pv-knock", "03", "thesis", T_NAME, "SENSOR RESEARCH", "신호 수집부터 모델 검증까지의 처리 순서",
                "같은 아크릴판에서 수집한 신호를 전처리하고, 입력 특징을 바꿔 가며 위치 분류 정확도를 비교",
                fig_split(FIGK, "실험 과정 순서도",
                 [("수집 조건", ["피에조 센서 8개로 " + K("2,500Hz") + ", 0.4초씩 수집", "9개 구역을 140회씩 두드려 데이터 확보"]),
                  ("전처리와 특징 선별", ["하이패스 필터와 평탄화 후 주파수 영역 계산", K("다중 선형회귀") + "로 시간 4개·주파수 3개·시간 차 1개 선별"]),
                  ("모델 비교와 검증", ["K-NN·SVM·ANN의 위치 분류 정확도 비교", "주파수 영역 특징에서 K-NN " + K("97.88%")])]))

# 겹치는 내용 정리: 관제 화면 쪽의 '통신 단절' 항목은 명령 구조 쪽으로 옮겼으므로 정지·재개 명령으로 바꾼다
FIX_CONTROL = [('<section><h3>통신 단절과 정지 처리</h3><p>0.25초마다 생존 신호 교환<br/><strong>3초간 응답이 없으면 팔 정지·작업 보류</strong></p></section>',
                '<section><h3>정지·재개 명령</h3><p>비상정지는 작업 실행 중에도 즉시 전달<br/><strong>재시작·초기화는 일시정지 상태에서만 수락</strong></p></section>'),
               ('동작을 가르치는 화면과 작업을 요청하는 화면을 만들고, 통신이 끊기면 팔이 멈추게 했습니다', '동작을 가르치는 화면과 작업을 요청하는 화면을 만들고, 관제 화면에서 정지·재개 명령을 보내게 했습니다')]

# 문체 통일: 부제와 개요의 '~습니다'를 설명 항목과 같은 명사형으로 바꾼다 (소개 쪽의 한 줄 소개는 그대로 둠)
NOUN = [("게 했습니다", "게 구성"), ("만들었습니다", "제작"), ("주고받았습니다", "교환"), ("줄였습니다", "줄임"), ("나눴습니다", "나눔"), ("을 선정했습니다", " 선정"), ("정했습니다", "결정"), ("고쳤습니다", "개선"),
        ("했습니다", ""), ("합니다", "")]
def nounify(a):
    for old, new in NOUN: a = a.replace(old, new)
    return a

# 표기 통일: ROS2 Action, Raspberry Pi 5 / Pi 5, 1~4층, 부제 끝말
WORDS = [("완제품 팔레트 · CAD 정합", "완제품 팔레트 · 설계 형상 맞춤"), ("Pi에 맞게 경량화", "Pi 5에 맞게 경량화"),
         ("모델로 영역을 나눔", "모델로 영역 구분"), ("음성으로 알려 주게 구성", "<strong>음성으로 안내</strong>"),
         ("지그 도착부터 조립, 완제품 하차까지 맡는", "<strong>지그 도착부터 조립, 완제품 하차까지</strong> 맡는"),
         ("이동체와 로봇팔을 결합한 물품", "<strong>이동체와 로봇팔을 결합</strong>한 물품"),
         ("시각장애인의 보행을 돕는 웨어러블 장치를", "<strong>시각장애인의 보행을 돕는 웨어러블 장치</strong>를"),
         ("서보 6개는 PCA9685로 제어하고, 티칭한 동작은 Flash에 저장", "서보 6개는 <strong>PCA9685</strong>로 제어하고, 티칭한 동작은 <strong>Flash에 저장</strong>"),
         ("공급·가공·분류·저장 공정을 연결", "<strong>공급·가공·분류·저장 공정</strong>을 연결"),
         ("가공 횟수와 시간을 지정하고", "<strong>가공 횟수와 시간을 지정</strong>하고"),
         ("진동을 8개의 피에조 센서로 수집", "진동을 <strong>8개의 피에조 센서</strong>로 수집"),
         ("노크 위치를 9개 구역으로 구분", "노크 위치를 <strong>9개 구역</strong>으로 구분"), ("YOLO26n 객체 검출</strong> 모델", "YOLO26n 객체 탐지</strong> 모델"),
         ("티칭 GUI · Raspberry Pi 5 연동 ·", "티칭 GUI · Pi 5 실행 제어·관제 연동 ·")]
def unify(a):
    a = a.replace("ROS2 액션", "ROS2 Action").replace("Raspberry Pi5", "Raspberry Pi 5")
    a = re.sub(r"(?<![A-Za-z/\-_.])Pi5", "Pi 5", a)
    a = a.replace("1–4층", "1~4층").replace("간섭을 줄임", "간섭 감소")
    for old, new in WORDS: a = a.replace(old, new)
    return a


NEW = {"pv-pose": S_POSE, "pv-arch": S_ARCH, "pv-fw": S_FW, "pv-traj": S_TRAJ, "pv-sim": S_SIM, "pv-walk": S_WALK, "pv-knock": S_KNOCK}
CONTROL = ["profile", "resume", "opencv", "pv-arch", "opencv-locate", "pv-pose", "pv-sim", "opencv-inspect", "robot", "pv-fw", "pv-traj", "plc", "plc-detail"]
VISION = ["profile", "resume", "opencv", "pv-arch", "opencv-locate", "pv-pose", "opencv-model", "opencv-inspect", "vision", "pv-walk", "thesis", "pv-knock"]
# 합본(피지컬 AI): 두 구성의 로봇팔 쪽을 모두 싣고 겹치는 쪽은 한 번만. 01 로봇팔, 02 운반 로봇, 03 보행 보조, 04 PLC (노크 연구 제외)
PHYSICAL = ["profile", "resume", "opencv", "pv-arch", "opencv-locate", "pv-pose", "opencv-model", "opencv-inspect", "pv-sim", "opencv-gui",
            "robot", "pv-fw", "pv-traj", "vision", "pv-walk", "plc", "plc-detail"]
PHYSICAL_NO = {"pv-walk": ("02", "03")}

def apply(variant, A):
    """Return the slide order for this variant; A is updated in place."""
    order = {"control": CONTROL, "vision": VISION, "physical": PHYSICAL}[variant]
    done = {}
    fixed = 0
    for k in order:
        a = NEW[k] if k in NEW else A[k]
        if variant != "vision":
            for old, new in FIX_CONTROL:
                if old in a: a = a.replace(old, new); fixed += 1
        if variant == "physical" and k in PHYSICAL_NO:
            o, n = PHYSICAL_NO[k]
            assert a.count('class="project-number">%s</b>' % o) == 1, k
            a = a.replace('aria-label="프로젝트 %s" class="project-number">%s</b>' % (o, o), 'aria-label="프로젝트 %s" class="project-number">%s</b>' % (n, n))
        if k != "profile": a = nounify(a)
        done[k] = unify(a)
    assert variant == "vision" or fixed == len(FIX_CONTROL), fixed
    proj = [re.search(r'data-project="([^"]+)"', done[k]).group(1) for k in order]
    seen = {}
    for k, pj in zip(order, proj):
        seen[pj] = seen.get(pj, 0) + 1
        done[k] = re.sub(r'<span class="part-number">[^<]*</span>', '<span class="part-number">%d / %d</span>' % (seen[pj], proj.count(pj)), done[k])
    A.update(done)
    return order
