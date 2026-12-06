"""Ruby v3, the Neurospicy Chilli. Polished vector style.
ruby_svg(mouth, blink, tilt, expr, pose, shoes, w, h) -> SVG (viewBox 600x900)."""

YEL = "#FFC107"

DEFS = '''<defs>
 <radialGradient id="rbBody" cx="0.32" cy="0.28" r="0.85">
  <stop offset="0" stop-color="#FF8A5C"/><stop offset="0.45" stop-color="#FF4B2B"/><stop offset="1" stop-color="#B8240E"/></radialGradient>
 <linearGradient id="rbLeaf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5FD08E"/><stop offset="1" stop-color="#23894F"/></linearGradient>
 <linearGradient id="rbStalk" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#2E9C5E"/><stop offset="1" stop-color="#5FD08E"/></linearGradient>
 <radialGradient id="rbCup" cx="0.35" cy="0.3" r="0.8"><stop offset="0" stop-color="#FFE07A"/><stop offset="0.55" stop-color="#FFC107"/><stop offset="1" stop-color="#D99A00"/></radialGradient>
 <linearGradient id="rbBand" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE07A"/><stop offset="1" stop-color="#E0A800"/></linearGradient>
 <linearGradient id="rbMetal" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8A8F98"/><stop offset=".5" stop-color="#E6E9EE"/><stop offset="1" stop-color="#8A8F98"/></linearGradient>
 <radialGradient id="rbBlush"><stop offset="0" stop-color="#FFB199" stop-opacity=".9"/><stop offset="1" stop-color="#FFB199" stop-opacity="0"/></radialGradient>
 <radialGradient id="rbIris" cx=".5" cy=".4" r=".6"><stop offset="0" stop-color="#7A4A1E"/><stop offset="1" stop-color="#2B1606"/></radialGradient>
 <radialGradient id="rbShadow"><stop offset="0" stop-color="#000" stop-opacity=".55"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
 <linearGradient id="rbSole" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#D8D4CC"/></linearGradient>
</defs>'''

MOUTHS = {
    "closed": '<path d="M272 478 Q300 500 328 478" fill="none" stroke="#2A0A04" stroke-width="9" stroke-linecap="round"/>',
    "smirk":  '<path d="M268 482 Q300 496 334 470" fill="none" stroke="#2A0A04" stroke-width="9" stroke-linecap="round"/>',
    "small":  '<path d="M274 472 Q300 470 326 472 Q319 508 300 510 Q281 508 274 472Z" fill="#3A0C06"/><path d="M285 495 Q300 504 315 495 Q310 507 300 508 Q290 507 285 495Z" fill="#FF7F72"/>',
    "open":   '<path d="M266 466 Q300 462 334 466 Q328 536 300 540 Q272 536 266 466Z" fill="#3A0C06"/><path d="M281 512 Q300 528 319 512 Q314 534 300 536 Q286 534 281 512Z" fill="#FF7F72"/><path d="M281 466 L319 466 L317 477 Q300 480 283 477Z" fill="#FFFFFF"/>',
    "wide":   '<path d="M256 462 Q300 454 344 462 Q338 556 300 562 Q262 556 256 462Z" fill="#3A0C06"/><path d="M275 522 Q300 546 325 522 Q318 556 300 558 Q282 556 275 522Z" fill="#FF7F72"/><path d="M275 462 L325 462 L322 476 Q300 480 278 476Z" fill="#FFFFFF"/>',
    "oo":     '<ellipse cx="300" cy="492" rx="20" ry="26" fill="#3A0C06"/><ellipse cx="300" cy="506" rx="11" ry="8" fill="#FF7F72"/>',
}

def _eyes(expr, blink):
    L, R, Y = 248, 352, 380
    if blink:
        return "".join(f'<path d="M{c-26} {Y} Q{c} {Y+14} {c+26} {Y}" stroke="#2A0A04" stroke-width="9" fill="none" stroke-linecap="round"/>' for c in (L, R))
    rx, ry, ir = 27, 33, 17
    px, py = 4, 5
    if expr == "surprised": rx, ry, ir = 30, 38, 13; px, py = 0, 0
    if expr == "thinking": px, py = 10, -12
    if expr == "concerned": px, py = 1, 7
    o = ""
    for c in (L, R):
        o += (f'<ellipse cx="{c}" cy="{Y}" rx="{rx}" ry="{ry}" fill="#FFFDF8" stroke="#2A0A04" stroke-width="5"/>'
              f'<circle cx="{c+px}" cy="{Y+py}" r="{ir}" fill="url(#rbIris)"/>'
              f'<circle cx="{c+px}" cy="{Y+py}" r="{ir*0.5:.0f}" fill="#120600"/>'
              f'<circle cx="{c+px+6}" cy="{Y+py-7}" r="5.5" fill="#fff"/><circle cx="{c+px-5}" cy="{Y+py+6}" r="2.5" fill="#fff" opacity=".8"/>')
    if expr == "cheeky":
        for c in (L, R):
            o += f'<path d="M{c-rx-3} {Y+2} A{rx+3} {ry+3} 0 0 1 {c+rx+3} {Y+2}Z" fill="#E8401F" stroke="#2A0A04" stroke-width="5"/>'
    o += (f'<path d="M{L-22} {Y-24} Q{L-32} {Y-32} {L-40} {Y-32}" stroke="#2A0A04" stroke-width="6" fill="none" stroke-linecap="round"/>'
          f'<path d="M{R+22} {Y-24} Q{R+32} {Y-32} {R+40} {Y-32}" stroke="#2A0A04" stroke-width="6" fill="none" stroke-linecap="round"/>')
    return o

def _brows(expr):
    L, R = 248, 352
    a = {"surprised": (-40, -40, -40, -40), "thinking": (-14, -14, -42, -32),
         "concerned": (-8, -28, -28, -8), "cheeky": (-16, -8, -32, -24)}.get(expr, (-22, -22, -22, -22))
    ly0, ly1, ry0, ry1 = [326 + v for v in a]
    return (f'<path d="M{L-28} {ly0} Q{L} {min(ly0,ly1)-13} {L+26} {ly1}" stroke="#2A0A04" stroke-width="10" fill="none" stroke-linecap="round"/>'
            f'<path d="M{R-26} {ry0} Q{R} {min(ry0,ry1)-13} {R+28} {ry1}" stroke="#2A0A04" stroke-width="10" fill="none" stroke-linecap="round"/>')

def _limb(d, w=26):
    return (f'<path d="{d}" stroke="#2A0A04" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" stroke="{YEL}" stroke-width="{w-12}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')

def _glove(x, y, flip=1, up=False):
    # mitten with thumb
    th = (f'<ellipse cx="{x-16*flip}" cy="{y-(14 if up else -4)}" rx="10" ry="14" transform="rotate({-30*flip} {x-16*flip} {y})" fill="#FFF8E6" stroke="#2A0A04" stroke-width="6"/>')
    return th + f'<ellipse cx="{x}" cy="{y}" rx="22" ry="24" fill="#FFF8E6" stroke="#2A0A04" stroke-width="7"/><path d="M{x-10} {y-6} Q{x} {y-14} {x+10} {y-6}" stroke="#E2D8C2" stroke-width="4" fill="none"/>'

POSES = {
    "wave":  lambda: (_limb("M196 560 Q128 600 124 676") + _glove(124, 684, 1), _limb("M410 548 Q520 520 540 380") + _glove(542, 366, -1, True)),
    "point": lambda: (_limb("M196 560 Q128 600 124 676") + _glove(124, 684, 1), _limb("M404 540 Q476 462 520 318") + _glove(522, 306, -1, True)),
    "hips":  lambda: (_limb("M200 520 Q104 520 118 606 L164 578") + _glove(166, 574, 1), _limb("M400 520 Q496 520 482 606 L436 578") + _glove(434, 574, -1)),
}

def _shoes(kind):
    legs = _limb("M326 690 L314 812", 24) + _limb("M386 680 L404 812", 24)
    if kind == "heels":
        legs = _limb("M326 690 L318 806", 24) + _limb("M386 680 L398 806", 24)
        s = ''
        for x in (318, 398):
            s += (f'<path d="M{x-24} 820 L{x-26} 868" stroke="#2A0A04" stroke-width="14" stroke-linecap="round"/>'
                  f'<path d="M{x-24} 820 L{x-26} 866" stroke="#FF4B2B" stroke-width="6" stroke-linecap="round"/>'
                  f'<path d="M{x-30} 796 Q{x-34} 826 {x-22} 832 Q{x} 840 {x+22} 860 Q{x+50} 874 {x+58} 858 Q{x+56} 840 {x+28} 830 Q{x+10} 822 {x+6} 800 Q{x-12} 808 {x-30} 796Z" fill="#FF4B2B" stroke="#2A0A04" stroke-width="7" stroke-linejoin="round"/>'
                  f'<path d="M{x-22} 812 Q{x-4} 818 {x+4} 808" stroke="{YEL}" stroke-width="6" fill="none" stroke-linecap="round"/>'
                  f'<path d="M{x+30} 846 Q{x+44} 852 {x+50} 858" stroke="#FF9A82" stroke-width="4" fill="none" stroke-linecap="round"/>')
        return legs + s
    s = ''
    for x in (300, 418):
        s += (f'<path d="M{x-46} 846 L{x-46} 822 Q{x-44} 800 {x-12} 796 L{x+8} 796 Q{x+46} 802 {x+52} 830 L{x+52} 846Z" fill="{YEL}" stroke="#2A0A04" stroke-width="7" stroke-linejoin="round"/>'
              f'<path d="M{x-50} 846 L{x+56} 846 L{x+56} 866 Q{x+56} 872 {x+50} 872 L{x-44} 872 Q{x-50} 872 {x-50} 866Z" fill="url(#rbSole)" stroke="#2A0A04" stroke-width="7" stroke-linejoin="round"/>'
              f'<path d="M{x-14} 806 L{x+18} 816 M{x-10} 816 L{x+22} 826" stroke="#2A0A04" stroke-width="5" stroke-linecap="round"/>'
              f'<path d="M{x-46} 834 L{x+52} 834" stroke="#FF4B2B" stroke-width="6"/>')
    return legs + s

BODY = "M300 176 C414 174 470 248 468 352 C466 452 432 520 414 588 C400 640 404 690 440 710 C472 728 502 708 500 682 C528 738 482 784 422 770 C350 752 312 690 292 630 C266 554 152 490 136 372 C122 262 186 178 300 176Z"

def ruby_svg(mouth="closed", blink=False, tilt=0, expr="happy", pose="wave", shoes="trainers", w=600, h=900):
    la, ra = POSES.get(pose, POSES["wave"])()
    m = "smirk" if expr == "cheeky" and mouth == "closed" else mouth
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 900" width="{w}" height="{h}">{DEFS}
<ellipse cx="360" cy="874" rx="170" ry="20" fill="url(#rbShadow)"/>
<g transform="rotate({tilt} 340 860)">
 {_shoes(shoes)}
 {la}{ra}
 <path d="{BODY}" fill="url(#rbBody)" stroke="#2A0A04" stroke-width="9" stroke-linejoin="round"/>
 <path d="M190 262 C166 310 164 376 180 440 C198 504 236 556 278 600" stroke="#FFFFFF" stroke-width="15" fill="none" stroke-linecap="round" opacity=".38"/>
 <ellipse cx="226" cy="246" rx="24" ry="12" transform="rotate(-30 226 246)" fill="#fff" opacity=".7"/>
 <path d="M452 380 C446 460 420 520 404 584" stroke="#7E1606" stroke-width="10" fill="none" stroke-linecap="round" opacity=".35"/>
 <!-- calyx + stalk -->
 <path d="M300 176 C298 124 328 92 362 102 C390 110 386 146 358 142" stroke="#2A0A04" stroke-width="30" fill="none" stroke-linecap="round"/>
 <path d="M300 176 C298 124 328 92 362 102 C390 110 386 146 358 142" stroke="url(#rbStalk)" stroke-width="17" fill="none" stroke-linecap="round"/>
 <path d="M190 226 Q200 172 254 180 Q276 152 300 170 Q324 152 346 180 Q400 172 410 226 Q384 214 364 238 Q344 206 322 232 Q300 206 278 232 Q256 206 236 238 Q216 214 190 226Z"
       fill="url(#rbLeaf)" stroke="#2A0A04" stroke-width="8" stroke-linejoin="round"/>
 <path d="M230 196 Q262 186 288 192" stroke="#B9F0CF" stroke-width="6" fill="none" stroke-linecap="round" opacity=".7"/>
 <!-- headphones: padded band -->
 <path d="M148 330 C134 120 466 120 452 330" stroke="#2A0A04" stroke-width="44" fill="none" stroke-linecap="round"/>
 <path d="M148 330 C134 120 466 120 452 330" stroke="url(#rbBand)" stroke-width="30" fill="none" stroke-linecap="round"/>
 <path d="M170 300 C162 150 438 150 430 300" stroke="#2B2B2B" stroke-width="16" fill="none" stroke-linecap="round"/>
 <path d="M196 196 C250 150 350 150 404 196" stroke="#FFF2B8" stroke-width="6" fill="none" stroke-linecap="round" opacity=".8"/>
 <!-- sliders -->
 <rect x="136" y="296" width="24" height="44" rx="6" fill="url(#rbMetal)" stroke="#2A0A04" stroke-width="5"/>
 <rect x="440" y="296" width="24" height="44" rx="6" fill="url(#rbMetal)" stroke="#2A0A04" stroke-width="5"/>
 <!-- ear cups: cushion + shell -->
 <ellipse cx="166" cy="396" rx="36" ry="66" fill="#2B2B2B" stroke="#2A0A04" stroke-width="6"/>
 <ellipse cx="434" cy="396" rx="36" ry="66" fill="#2B2B2B" stroke="#2A0A04" stroke-width="6"/>
 <ellipse cx="138" cy="396" rx="46" ry="66" fill="url(#rbCup)" stroke="#2A0A04" stroke-width="8"/>
 <ellipse cx="462" cy="396" rx="46" ry="66" fill="url(#rbCup)" stroke="#2A0A04" stroke-width="8"/>
 <ellipse cx="134" cy="396" rx="26" ry="40" fill="none" stroke="#C98E00" stroke-width="5"/>
 <ellipse cx="466" cy="396" rx="26" ry="40" fill="none" stroke="#C98E00" stroke-width="5"/>
 <ellipse cx="122" cy="370" rx="12" ry="20" fill="#FFF2B8" opacity=".75"/>
 <ellipse cx="452" cy="370" rx="12" ry="20" fill="#FFF2B8" opacity=".75"/>
 <!-- mic boom -->
 <path d="M150 458 C156 522 196 542 236 534" stroke="#2A0A04" stroke-width="11" fill="none" stroke-linecap="round"/>
 <path d="M150 458 C156 522 196 542 236 534" stroke="#555" stroke-width="4" fill="none" stroke-linecap="round"/>
 <ellipse cx="244" cy="533" rx="15" ry="12" fill="#2B2B2B" stroke="#2A0A04" stroke-width="4"/>
 <!-- face -->
 <ellipse cx="226" cy="448" rx="30" ry="18" fill="url(#rbBlush)"/>
 <ellipse cx="374" cy="448" rx="30" ry="18" fill="url(#rbBlush)"/>
 <g fill="{YEL}"><circle cx="220" cy="442" r="3.5"/><circle cx="234" cy="454" r="3"/><circle cx="210" cy="456" r="3"/>
 <circle cx="380" cy="442" r="3.5"/><circle cx="366" cy="454" r="3"/><circle cx="390" cy="456" r="3"/></g>
 {_brows(expr)}
 {_eyes(expr, blink)}
 {MOUTHS[m]}
</g></svg>'''
