"""A schematic night panorama for the Gotham index, drawn in layered silhouettes."""
from random import Random


def skyline():
    rng = Random(1939)
    parts = ['''<svg class="nightscape" viewBox="0 0 1000 760" preserveAspectRatio="none"
        aria-hidden="true" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <linearGradient id="dusk" x2="0" y2="1">
        <stop stop-color="#290f20"/><stop offset=".27" stop-color="#aa3031"/>
        <stop offset=".49" stop-color="#ef7244"/><stop offset=".85" stop-color="#381926"/>
      </linearGradient>
      <linearGradient id="river" x2=".2" y2="1">
        <stop stop-color="#853133"/><stop offset="1" stop-color="#131722"/>
      </linearGradient>
      <linearGradient id="signal" x2=".4" y2="1">
        <stop stop-color="#ffe4a0" stop-opacity="0"/><stop offset="1" stop-color="#ffe4a0" stop-opacity=".5"/>
      </linearGradient>
      <pattern id="lamps" width="26" height="36" patternUnits="userSpaceOnUse">
        <path fill="#e3924d" d="M3 6h3v8H3zm9 0h4v8h-4zm0 17h4v7h-4z"/>
      </pattern>
      <pattern id="fins" width="13" height="10" patternUnits="userSpaceOnUse">
        <rect width="4" height="10" fill="#080915" opacity=".5"/>
      </pattern>
    </defs>
    <rect width="1000" height="760" fill="url(#dusk)"/>
    <circle cx="660" cy="135" r="96" fill="#f5b269"/>
    <circle cx="660" cy="135" r="102" fill="none" stroke="#c66a48"/>
    <path fill="#651927" opacity=".72" d="M0 110L338 91 98 83 232 71 0 63ZM1000 42L678 73 906 64 792 91 1000 81ZM290 160L702 119 603 140 780 141 521 156 434 181Z"/>
    <path fill="#e67249" d="M542 176L805 152 774 165 834 166 673 177ZM28 124l243-20-48 11 110 2Z"/>
    <path fill="url(#signal)" d="M517 387L108 0H297ZM525 386L901 0H981Z"/>''']
    add = parts.append

    def tower(x, base, w, h, wall, shade, lights):
        top = base - h
        side = w // 4
        add(f'<g transform="translate({x} {top})"><path fill="{wall}" '
            f'd="M0 {h}V0h{w}v{h}zM{side} 0v-12h{w - 2*side}V0Z"/>'
            f'<path fill="{shade}" d="M0 0h{side}v{h}H0z"/>'
            f'<rect x="{side+3}" y="8" width="{w-side-6}" height="{h-10}" fill="url(#lamps)" opacity="{lights}"/>'
            '</g>')

    for x in range(-15, 1000, 27):
        tower(x, 440, rng.randint(28, 64), rng.randint(105, 216), '#752437', '#5c202e', .22)
    add('''<path fill="#291624" d="M0 303Q122 224 198 240L330 300 377 402H0ZM726 259L830 227 1000 207V439H690Z"/>
    <!-- West hill and manor -->
    <g fill="#1d1421"><path d="M52 278V171H37L77 131 107 163V118L128 77 150 118V160L188 125 224 165V245ZM71 148v-30h8v28ZM192 146v-35h10v35Z"/>
    <path fill="#df834e" d="M120 124h5v14h-5zm10 0h5v14h-5zm-63 54h14v12H67zm27 0h5v12h-5zm91-9h16v19h-16z"/>
    <path d="M0 313V205l8 25 18-101 18 92 9-48 20 104ZM206 255l29-109 17 84 14-47 27 127Z"/></g>
    <!-- East hill, paired gate towers -->
    <path fill="#281323" d="M776 248V128H764L797 68 828 128H817V151H892V129H880L913 68 945 129H933V250ZM825 158L854 123 882 158Z"/>
    <path stroke="#ee9050" stroke-width="5" d="M790 132v17m11-17v17m106-17v17m11-17v17"/>
    <circle cx="854" cy="150" r="8" fill="#e9995a"/>
    <path fill="#15121f" d="M936 228l19-73 8 23 17-86 20 91v120z"/>
    <path fill="#201526" d="M0 364L1000 291v15L0 382Z"/>
    <path stroke="#201526" stroke-width="7" d="M0 356L1000 284M185 359v90m596-131v82m189-92v89"/>''')
    for x in range(0, 1000, 56):
        tower(x, 523, rng.randint(48, 83), rng.randint(100, 223), '#44192a', '#2e1626', .48)
    # Lit ribs on stepped skyscrapers.
    for x, y, w in [(365, 195, 82), (603, 164, 74), (476, 63, 114), (930, 260, 90)]:
        add(f'<g transform="translate({x} {y})"><g transform="scale({w/100} 1)">'
            '<path fill="#151324" d="M0 420V99H11V63H23V31H34V14H47V-36H53V14H66V31H77V63H89V99H100V420Z"/>'
            '<path fill="#71303a" d="M66 14H48V358H98V99H89V63H77V31H66Z"/>'
            '<path stroke="#ee9253" stroke-width="3" d="M58 28v91m8-77v86m9-55v94m10-47v77"/>'
            '<rect x="10" y="138" width="82" height="250" fill="url(#lamps)" opacity=".56"/>'
            '<rect x="10" y="126" width="90" height="275" fill="url(#fins)"/></g></g>')
    add('''<!-- University portico, central police building and beacon -->
    <path fill="#1c1621" d="M171 391l97-72 98 72ZM185 398h165v96H185Z"/>
    <path stroke="#cf6a48" stroke-width="7" d="M198 401v69m23-69v69m23-69v69m23-69v69m23-69v69m23-69v69m23-69v69"/>
    <path fill="#16131f" d="M398 576V425h43V378h48v-14h61v14h45v47h44v150Z"/>
    <rect x="447" y="397" width="140" height="150" fill="url(#lamps)"/>
    <rect x="458" y="437" width="118" height="130" fill="url(#fins)"/>
    <path fill="#17121e" d="M501 366l-26-31 38-21 16 51Z"/><path stroke="#fff1a1" stroke-width="5" d="M475 335l38-21"/>
    <!-- Nightclub marquee -->
    <path fill="#1c1726" d="M699 525V391L732 366V353H854V370L885 392V526Z"/>
    <path stroke="#f9ad70" stroke-width="3" fill="none" d="M700 392H885M705 400H880M732 365H854M738 374H845"/>
    <path fill="#e2955b" d="M765 352l14-27 12 7 12-19 26 39Z"/>
    <rect x="704" y="411" width="166" height="97" fill="url(#lamps)"/>
    <path fill="#100f1a" d="M0 275L130 291 198 356 249 507 234 619 0 739Z"/>
    <path fill="#381a29" d="M0 303L103 320 77 341 171 371 49 396 92 373 0 376ZM0 430l141-32-52 32 71-8L0 492Z"/>
    <path fill="#762c35" d="M0 611l73-90 62-31 66 30-58 4-51 28Z"/>
    <path fill="url(#river)" d="M0 599L1000 490V760H0Z"/>''')
    for _ in range(96):
        x, y = rng.randrange(440, 1000), rng.randrange(550, 760)
        add(f'<path stroke="{rng.choice(("#bd5842","#241927","#ef9652"))}" opacity=".6" '
            f'd="M{x} {y}l{rng.randint(9,81)} -2"/>')
    add('''<path fill="#100f1a" d="M0 687L1000 454V475L0 731ZM628 563v112h31V550Zm256-61v99h28V490Z"/>
    <path stroke="#130f1a" stroke-width="4" d="M0 679L1000 447M667 449v106m57-125v112m165-153v95M534 524L825 424 980 397" fill="none"/>
    <path fill="#0c0e17" d="M57 760V684L323 570 596 603 702 760Z"/>
    <path fill="#692838" d="M252 760L415 573 439 573 423 760Z"/>
    <path fill="#e5844c" d="M294 760l131-187-59 107 18 4-36 17Z"/>''')
    for args in [(176,743,94,206),(234,690,105,229),(294,657,83,121),(452,676,90,182),(486,731,107,162),(559,786,94,139)]:
        tower(*args, '#15131f', '#0c0c16', .52)
    add('''<path d="M1000 687L695 720 674 760H1000ZM935 718V498L816 564 817 578 916 548V731Z" fill="#0b0e18"/>
    <path d="M922 523L810 573 821 619M913 571l31 88m-30 5 29-79" fill="none" stroke="#0b0e18" stroke-width="6"/>
    <rect x="16" y="16" width="968" height="728" fill="none" stroke="#d9af74" opacity=".5"/>
    <path stroke="#e6bb7e" stroke-width="3" fill="none" d="M16 67V16H67M933 16h51v51M16 693v51h51M933 744h51v-51"/>
    </svg>''')
    return ''.join(parts)
