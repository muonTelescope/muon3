// Written by native.py. Do not edit.
const Power = () => (
  <group name="Power" subcircuit exposeNets routeRemaining autorouterVersion="latest" pack>
    <chip name="J1" manufacturerPartNumber="TYPE-C 16PIN 2MD(073)" supplierPartNumbers={{ jlcpcb: ["C2765186"] }} connections={{"pin1": "net.GND", "pin2": "net.V5V", "pin3": "net.CC1", "pin7": "net.V5V", "pin8": "net.GND", "pin9": "net.GND", "pin10": "net.V5V", "pin11": "net.CC2", "pin15": "net.V5V", "pin16": "net.GND", "pin17": "net.GND", "pin18": "net.GND", "pin19": "net.GND", "pin20": "net.GND"}} footprint={<footprint><smtpad portHints={["pin1"]} shape="rect" layer="top" pcbX={-3.2000} pcbY={2.4150} width={0.5500} height={1.0200} /><smtpad portHints={["pin2"]} shape="rect" layer="top" pcbX={-2.3999} pcbY={2.3750} width={0.5500} height={1.1000} /><smtpad portHints={["pin3"]} shape="rect" layer="top" pcbX={-1.2498} pcbY={2.3750} width={0.3000} height={1.1000} /><smtpad portHints={["pin4"]} shape="rect" layer="top" pcbX={-0.2501} pcbY={2.3750} width={0.3000} height={1.1000} /><smtpad portHints={["pin5"]} shape="rect" layer="top" pcbX={0.2501} pcbY={2.3750} width={0.3000} height={1.1000} /><smtpad portHints={["pin6"]} shape="rect" layer="top" pcbX={1.2501} pcbY={2.3750} width={0.3000} height={1.1000} /><smtpad portHints={["pin7"]} shape="rect" layer="top" pcbX={2.4002} pcbY={2.3750} width={0.5500} height={1.1000} /><smtpad portHints={["pin8"]} shape="rect" layer="top" pcbX={3.2000} pcbY={2.4150} width={0.5500} height={1.0200} /><smtpad portHints={["pin9"]} shape="rect" layer="top" pcbX={3.2000} pcbY={2.4150} width={0.5500} height={1.0200} /><smtpad portHints={["pin10"]} shape="rect" layer="top" pcbX={2.4002} pcbY={2.3750} width={0.5500} height={1.1000} /><smtpad portHints={["pin11"]} shape="rect" layer="top" pcbX={1.7502} pcbY={2.3750} width={0.3000} height={1.1000} /><smtpad portHints={["pin12"]} shape="rect" layer="top" pcbX={0.7499} pcbY={2.3750} width={0.3000} height={1.1000} /><smtpad portHints={["pin13"]} shape="rect" layer="top" pcbX={-0.7499} pcbY={2.3750} width={0.3000} height={1.1000} /><smtpad portHints={["pin14"]} shape="rect" layer="top" pcbX={-1.7499} pcbY={2.3750} width={0.3000} height={1.1000} /><smtpad portHints={["pin15"]} shape="rect" layer="top" pcbX={-2.3999} pcbY={2.3750} width={0.5500} height={1.1000} /><smtpad portHints={["pin16"]} shape="rect" layer="top" pcbX={-3.2000} pcbY={2.4150} width={0.5500} height={1.0200} /><platedhole portHints={["pin17"]} shape="pill" pcbX={-4.3250} pcbY={1.8251} holeWidth={0.600} holeHeight={1.300} outerWidth={1.100} outerHeight={1.900} /><platedhole portHints={["pin18"]} shape="pill" pcbX={-4.3250} pcbY={-2.3750} holeWidth={0.600} holeHeight={1.000} outerWidth={1.200} outerHeight={1.600} /><platedhole portHints={["pin19"]} shape="pill" pcbX={4.3250} pcbY={1.8251} holeWidth={0.600} holeHeight={1.300} outerWidth={1.100} outerHeight={1.900} /><platedhole portHints={["pin20"]} shape="pill" pcbX={4.3250} pcbY={-2.3750} holeWidth={0.600} holeHeight={1.000} outerWidth={1.200} outerHeight={1.600} /><hole pcbX={-2.8899} pcbY={1.3049} diameter={0.700} /><hole pcbX={2.8901} pcbY={1.3049} diameter={0.700} /></footprint>} />
    <resistor name="R1" resistance="5.1k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C2906948"] }} connections={{"pin1": "net.CC1", "pin2": "net.GND"}} />
    <resistor name="R2" resistance="5.1k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C2906948"] }} connections={{"pin1": "net.CC2", "pin2": "net.GND"}} />
    <capacitor name="C1" capacitance="10uF" footprint="0805" supplierPartNumbers={{ jlcpcb: ["C15850"] }} connections={{"pin1": "net.V5V", "pin2": "net.GND"}} />
    <chip name="U2" manufacturerPartNumber="TLV75733PDBVR" footprint="sot23_5" supplierPartNumbers={{ jlcpcb: ["C485517"] }} connections={{"pin1": "net.V5V", "pin2": "net.GND", "pin3": "net.V5V", "pin5": "net.V3V3"}} />
    <capacitor name="C2" capacitance="1uF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C52923"] }} connections={{"pin1": "net.V5V", "pin2": "net.GND"}} />
    <capacitor name="C3" capacitance="10uF" footprint="0603" supplierPartNumbers={{ jlcpcb: ["C19702"] }} connections={{"pin1": "net.V3V3", "pin2": "net.GND"}} />
    <chip name="U3" manufacturerPartNumber="TLV75733PDBVR" footprint="sot23_5" supplierPartNumbers={{ jlcpcb: ["C485517"] }} connections={{"pin1": "net.V5V", "pin2": "net.GND", "pin3": "net.V5V", "pin5": "net.V3V3A"}} />
    <capacitor name="C4" capacitance="1uF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C52923"] }} connections={{"pin1": "net.V5V", "pin2": "net.GND"}} />
    <capacitor name="C5" capacitance="10uF" footprint="0603" supplierPartNumbers={{ jlcpcb: ["C19702"] }} connections={{"pin1": "net.V3V3A", "pin2": "net.GND"}} />
    <capacitor name="C6" capacitance="10uF" footprint="0603" supplierPartNumbers={{ jlcpcb: ["C19702"] }} connections={{"pin1": "net.V3V3", "pin2": "net.GND"}} />
    <chip name="TP1" manufacturerPartNumber="5V" supplierPartNumbers={{ jlcpcb: ["TP"] }} connections={{"pin1": "net.V5V"}} footprint={<footprint><smtpad portHints={["pin1"]} shape="rect" layer="bottom" pcbX={-0.0000} pcbY={0.0000} width={1.4928} height={1.4928} /></footprint>} />
    <chip name="TP2" manufacturerPartNumber="GND" supplierPartNumbers={{ jlcpcb: ["TP"] }} connections={{"pin1": "net.GND"}} footprint={<footprint><smtpad portHints={["pin1"]} shape="rect" layer="bottom" pcbX={0.0000} pcbY={0.0000} width={1.4928} height={1.4928} /></footprint>} />
    <chip name="TP3" manufacturerPartNumber="3V3" supplierPartNumbers={{ jlcpcb: ["TP"] }} connections={{"pin1": "net.V3V3"}} footprint={<footprint><smtpad portHints={["pin1"]} shape="rect" layer="bottom" pcbX={-0.0000} pcbY={0.0000} width={1.4928} height={1.4928} /></footprint>} />
    <chip name="TP4" manufacturerPartNumber="3V3A" supplierPartNumbers={{ jlcpcb: ["TP"] }} connections={{"pin1": "net.V3V3A"}} footprint={<footprint><smtpad portHints={["pin1"]} shape="rect" layer="bottom" pcbX={0.0000} pcbY={0.0000} width={1.4928} height={1.4928} /></footprint>} />
    <chip name="TP5" manufacturerPartNumber="BOOT" supplierPartNumbers={{ jlcpcb: ["TP"] }} connections={{"pin1": "net.BOOT"}} footprint={<footprint><smtpad portHints={["pin1"]} shape="rect" layer="bottom" pcbX={0.0000} pcbY={0.0000} width={1.4928} height={1.4928} /></footprint>} />
    <chip name="TP6" manufacturerPartNumber="SWCLK" supplierPartNumbers={{ jlcpcb: ["TP"] }} connections={{"pin1": "net.SWCLK"}} footprint={<footprint><smtpad portHints={["pin1"]} shape="rect" layer="bottom" pcbX={-0.0000} pcbY={0.0000} width={1.4928} height={1.4928} /></footprint>} />
    <chip name="TP7" manufacturerPartNumber="SWDIO" supplierPartNumbers={{ jlcpcb: ["TP"] }} connections={{"pin1": "net.SWDIO"}} footprint={<footprint><smtpad portHints={["pin1"]} shape="rect" layer="bottom" pcbX={0.0000} pcbY={0.0000} width={1.4928} height={1.4928} /></footprint>} />
    <chip name="TP8" manufacturerPartNumber="RUN" supplierPartNumbers={{ jlcpcb: ["TP"] }} connections={{"pin1": "net.RUN"}} footprint={<footprint><smtpad portHints={["pin1"]} shape="rect" layer="bottom" pcbX={-0.0000} pcbY={0.0000} width={1.4928} height={1.4928} /></footprint>} />
  </group>
)

const Controller = () => (
  <group name="Controller" subcircuit exposeNets routeRemaining autorouterVersion="latest" pack>
    <chip name="U1" manufacturerPartNumber="RP2040" supplierPartNumbers={{ jlcpcb: ["C2040"] }} connections={{"pin1": "net.V3V3", "pin2": "net.LED", "pin3": "net.PHONE_EN", "pin4": "net.PCC1", "pin5": "net.PB1", "pin6": "net.PCC2", "pin7": "net.PB2", "pin10": "net.V3V3", "pin12": "net.HV_EN", "pin13": "net.TRIM0", "pin14": "net.TRIM1", "pin15": "net.HV_PWM", "pin16": "net.TRIM2", "pin17": "net.INJ", "pin18": "net.VPWM2", "pin19": "net.GND", "pin20": "net.XIN", "pin21": "net.XOUT", "pin22": "net.V3V3", "pin23": "net.V1V1", "pin24": "net.SWCLK", "pin25": "net.SWDIO", "pin26": "net.RUN", "pin27": "net.VPWM0", "pin28": "net.VPWM1", "pin29": "net.SDA", "pin30": "net.SCL", "pin32": "net.HIT1", "pin33": "net.V3V3", "pin35": "net.HIT0", "pin37": "net.HIT2", "pin38": "net.HV_MON", "pin39": "net.NTC0", "pin40": "net.NTC1", "pin41": "net.NTC2", "pin42": "net.V3V3", "pin43": "net.V3V3A", "pin44": "net.V3V3", "pin45": "net.V1V1", "pin46": "net.UDM", "pin47": "net.UDP", "pin48": "net.V3V3", "pin49": "net.V3V3", "pin50": "net.V1V1", "pin51": "net.QD3", "pin52": "net.QCK", "pin53": "net.QD0", "pin54": "net.QD2", "pin55": "net.QD1", "pin56": "net.QSS", "pin57": "net.GND"}} footprint={<footprint><smtpad portHints={["pin1"]} shape="rect" layer="top" pcbX={3.4375} pcbY={-2.6000} width={0.8750} height={0.2000} /><smtpad portHints={["pin2"]} shape="rect" layer="top" pcbX={3.4375} pcbY={-2.2000} width={0.8750} height={0.2000} /><smtpad portHints={["pin3"]} shape="rect" layer="top" pcbX={3.4375} pcbY={-1.8000} width={0.8750} height={0.2000} /><smtpad portHints={["pin4"]} shape="rect" layer="top" pcbX={3.4375} pcbY={-1.4000} width={0.8750} height={0.2000} /><smtpad portHints={["pin5"]} shape="rect" layer="top" pcbX={3.4375} pcbY={-1.0000} width={0.8750} height={0.2000} /><smtpad portHints={["pin6"]} shape="rect" layer="top" pcbX={3.4375} pcbY={-0.6000} width={0.8750} height={0.2000} /><smtpad portHints={["pin7"]} shape="rect" layer="top" pcbX={3.4375} pcbY={-0.2000} width={0.8750} height={0.2000} /><smtpad portHints={["pin8"]} shape="rect" layer="top" pcbX={3.4375} pcbY={0.2000} width={0.8750} height={0.2000} /><smtpad portHints={["pin9"]} shape="rect" layer="top" pcbX={3.4375} pcbY={0.6000} width={0.8750} height={0.2000} /><smtpad portHints={["pin10"]} shape="rect" layer="top" pcbX={3.4375} pcbY={1.0000} width={0.8750} height={0.2000} /><smtpad portHints={["pin11"]} shape="rect" layer="top" pcbX={3.4375} pcbY={1.4000} width={0.8750} height={0.2000} /><smtpad portHints={["pin12"]} shape="rect" layer="top" pcbX={3.4375} pcbY={1.8000} width={0.8750} height={0.2000} /><smtpad portHints={["pin13"]} shape="rect" layer="top" pcbX={3.4375} pcbY={2.2000} width={0.8750} height={0.2000} /><smtpad portHints={["pin14"]} shape="rect" layer="top" pcbX={3.4375} pcbY={2.6000} width={0.8750} height={0.2000} /><smtpad portHints={["pin15"]} shape="rect" layer="top" pcbX={2.6000} pcbY={3.4375} width={0.2000} height={0.8750} /><smtpad portHints={["pin16"]} shape="rect" layer="top" pcbX={2.2000} pcbY={3.4375} width={0.2000} height={0.8750} /><smtpad portHints={["pin17"]} shape="rect" layer="top" pcbX={1.8000} pcbY={3.4375} width={0.2000} height={0.8750} /><smtpad portHints={["pin18"]} shape="rect" layer="top" pcbX={1.4000} pcbY={3.4375} width={0.2000} height={0.8750} /><smtpad portHints={["pin19"]} shape="rect" layer="top" pcbX={1.0000} pcbY={3.4375} width={0.2000} height={0.8750} /><smtpad portHints={["pin20"]} shape="rect" layer="top" pcbX={0.6000} pcbY={3.4375} width={0.2000} height={0.8750} /><smtpad portHints={["pin21"]} shape="rect" layer="top" pcbX={0.2000} pcbY={3.4375} width={0.2000} height={0.8750} /><smtpad portHints={["pin22"]} shape="rect" layer="top" pcbX={-0.2000} pcbY={3.4375} width={0.2000} height={0.8750} /><smtpad portHints={["pin23"]} shape="rect" layer="top" pcbX={-0.6000} pcbY={3.4375} width={0.2000} height={0.8750} /><smtpad portHints={["pin24"]} shape="rect" layer="top" pcbX={-1.0000} pcbY={3.4375} width={0.2000} height={0.8750} /><smtpad portHints={["pin25"]} shape="rect" layer="top" pcbX={-1.4000} pcbY={3.4375} width={0.2000} height={0.8750} /><smtpad portHints={["pin26"]} shape="rect" layer="top" pcbX={-1.8000} pcbY={3.4375} width={0.2000} height={0.8750} /><smtpad portHints={["pin27"]} shape="rect" layer="top" pcbX={-2.2000} pcbY={3.4375} width={0.2000} height={0.8750} /><smtpad portHints={["pin28"]} shape="rect" layer="top" pcbX={-2.6000} pcbY={3.4375} width={0.2000} height={0.8750} /><smtpad portHints={["pin29"]} shape="rect" layer="top" pcbX={-3.4375} pcbY={2.6000} width={0.8750} height={0.2000} /><smtpad portHints={["pin30"]} shape="rect" layer="top" pcbX={-3.4375} pcbY={2.2000} width={0.8750} height={0.2000} /><smtpad portHints={["pin31"]} shape="rect" layer="top" pcbX={-3.4375} pcbY={1.8000} width={0.8750} height={0.2000} /><smtpad portHints={["pin32"]} shape="rect" layer="top" pcbX={-3.4375} pcbY={1.4000} width={0.8750} height={0.2000} /><smtpad portHints={["pin33"]} shape="rect" layer="top" pcbX={-3.4375} pcbY={1.0000} width={0.8750} height={0.2000} /><smtpad portHints={["pin34"]} shape="rect" layer="top" pcbX={-3.4375} pcbY={0.6000} width={0.8750} height={0.2000} /><smtpad portHints={["pin35"]} shape="rect" layer="top" pcbX={-3.4375} pcbY={0.2000} width={0.8750} height={0.2000} /><smtpad portHints={["pin36"]} shape="rect" layer="top" pcbX={-3.4375} pcbY={-0.2000} width={0.8750} height={0.2000} /><smtpad portHints={["pin37"]} shape="rect" layer="top" pcbX={-3.4375} pcbY={-0.6000} width={0.8750} height={0.2000} /><smtpad portHints={["pin38"]} shape="rect" layer="top" pcbX={-3.4375} pcbY={-1.0000} width={0.8750} height={0.2000} /><smtpad portHints={["pin39"]} shape="rect" layer="top" pcbX={-3.4375} pcbY={-1.4000} width={0.8750} height={0.2000} /><smtpad portHints={["pin40"]} shape="rect" layer="top" pcbX={-3.4375} pcbY={-1.8000} width={0.8750} height={0.2000} /><smtpad portHints={["pin41"]} shape="rect" layer="top" pcbX={-3.4375} pcbY={-2.2000} width={0.8750} height={0.2000} /><smtpad portHints={["pin42"]} shape="rect" layer="top" pcbX={-3.4375} pcbY={-2.6000} width={0.8750} height={0.2000} /><smtpad portHints={["pin43"]} shape="rect" layer="top" pcbX={-2.6000} pcbY={-3.4375} width={0.2000} height={0.8750} /><smtpad portHints={["pin44"]} shape="rect" layer="top" pcbX={-2.2000} pcbY={-3.4375} width={0.2000} height={0.8750} /><smtpad portHints={["pin45"]} shape="rect" layer="top" pcbX={-1.8000} pcbY={-3.4375} width={0.2000} height={0.8750} /><smtpad portHints={["pin46"]} shape="rect" layer="top" pcbX={-1.4000} pcbY={-3.4375} width={0.2000} height={0.8750} /><smtpad portHints={["pin47"]} shape="rect" layer="top" pcbX={-1.0000} pcbY={-3.4375} width={0.2000} height={0.8750} /><smtpad portHints={["pin48"]} shape="rect" layer="top" pcbX={-0.6000} pcbY={-3.4375} width={0.2000} height={0.8750} /><smtpad portHints={["pin49"]} shape="rect" layer="top" pcbX={-0.2000} pcbY={-3.4375} width={0.2000} height={0.8750} /><smtpad portHints={["pin50"]} shape="rect" layer="top" pcbX={0.2000} pcbY={-3.4375} width={0.2000} height={0.8750} /><smtpad portHints={["pin51"]} shape="rect" layer="top" pcbX={0.6000} pcbY={-3.4375} width={0.2000} height={0.8750} /><smtpad portHints={["pin52"]} shape="rect" layer="top" pcbX={1.0000} pcbY={-3.4375} width={0.2000} height={0.8750} /><smtpad portHints={["pin53"]} shape="rect" layer="top" pcbX={1.4000} pcbY={-3.4375} width={0.2000} height={0.8750} /><smtpad portHints={["pin54"]} shape="rect" layer="top" pcbX={1.8000} pcbY={-3.4375} width={0.2000} height={0.8750} /><smtpad portHints={["pin55"]} shape="rect" layer="top" pcbX={2.2000} pcbY={-3.4375} width={0.2000} height={0.8750} /><smtpad portHints={["pin56"]} shape="rect" layer="top" pcbX={2.6000} pcbY={-3.4375} width={0.2000} height={0.8750} /><smtpad portHints={["pin57"]} shape="rect" layer="top" pcbX={0.0000} pcbY={0.0000} width={3.2000} height={3.2000} /></footprint>} />
    <capacitor name="C7" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }} connections={{"pin1": "net.V3V3", "pin2": "net.GND"}} />
    <capacitor name="C8" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }} connections={{"pin1": "net.V3V3", "pin2": "net.GND"}} />
    <capacitor name="C9" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }} connections={{"pin1": "net.V3V3", "pin2": "net.GND"}} />
    <capacitor name="C10" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }} connections={{"pin1": "net.V3V3", "pin2": "net.GND"}} />
    <capacitor name="C11" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }} connections={{"pin1": "net.V3V3", "pin2": "net.GND"}} />
    <capacitor name="C12" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }} connections={{"pin1": "net.V3V3", "pin2": "net.GND"}} />
    <capacitor name="C13" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }} connections={{"pin1": "net.V3V3A", "pin2": "net.GND"}} />
    <capacitor name="C14" capacitance="1uF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C52923"] }} connections={{"pin1": "net.V3V3", "pin2": "net.GND"}} />
    <capacitor name="C15" capacitance="1uF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C52923"] }} connections={{"pin1": "net.V1V1", "pin2": "net.GND"}} />
    <capacitor name="C16" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }} connections={{"pin1": "net.V1V1", "pin2": "net.GND"}} />
    <capacitor name="C17" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }} connections={{"pin1": "net.V1V1", "pin2": "net.GND"}} />
    <resistor name="R3" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }} connections={{"pin1": "net.V3V3", "pin2": "net.RUN"}} />
    <resistor name="R4" resistance="5.1k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C2906948"] }} connections={{"pin1": "net.V3V3", "pin2": "net.SDA"}} />
    <resistor name="R5" resistance="5.1k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C2906948"] }} connections={{"pin1": "net.V3V3", "pin2": "net.SCL"}} />
    <resistor name="R6" resistance="1k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C11702"] }} connections={{"pin1": "net.V3V3", "pin2": "net.LED_A"}} />
    <chip name="D1" manufacturerPartNumber="KT-0603R" footprint="0603" supplierPartNumbers={{ jlcpcb: ["C2286"] }} connections={{"pin1": "net.LED", "pin2": "net.LED_A"}} />
    <chip name="Y1" manufacturerPartNumber="X322512MSB4SI" supplierPartNumbers={{ jlcpcb: ["C9002"] }} connections={{"pin1": "net.XIN", "pin2": "net.GND", "pin3": "net.XO", "pin4": "net.GND"}} footprint={<footprint><smtpad portHints={["pin1"]} shape="rect" layer="top" pcbX={1.1000} pcbY={0.8500} width={1.4000} height={1.2000} /><smtpad portHints={["pin2"]} shape="rect" layer="top" pcbX={-1.1000} pcbY={0.8500} width={1.4000} height={1.2000} /><smtpad portHints={["pin3"]} shape="rect" layer="top" pcbX={-1.1000} pcbY={-0.8500} width={1.4000} height={1.2000} /><smtpad portHints={["pin4"]} shape="rect" layer="top" pcbX={1.1000} pcbY={-0.8500} width={1.4000} height={1.2000} /></footprint>} />
    <resistor name="R7" resistance="1k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C11702"] }} connections={{"pin1": "net.XOUT", "pin2": "net.XO"}} />
    <capacitor name="C18" capacitance="33pF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1562"] }} connections={{"pin1": "net.XIN", "pin2": "net.GND"}} />
    <capacitor name="C19" capacitance="33pF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1562"] }} connections={{"pin1": "net.XO", "pin2": "net.GND"}} />
    <chip name="U4" manufacturerPartNumber="W25Q128JVSIQ" supplierPartNumbers={{ jlcpcb: ["C97521"] }} connections={{"pin1": "net.QSS", "pin2": "net.QD1", "pin3": "net.QD2", "pin4": "net.GND", "pin5": "net.QD0", "pin6": "net.QCK", "pin7": "net.QD3", "pin8": "net.V3V3"}} footprint={<footprint><smtpad portHints={["pin1"]} shape="rect" layer="top" pcbX={3.5875} pcbY={-1.9050} width={1.6250} height={0.6500} /><smtpad portHints={["pin2"]} shape="rect" layer="top" pcbX={3.5875} pcbY={-0.6350} width={1.6250} height={0.6500} /><smtpad portHints={["pin3"]} shape="rect" layer="top" pcbX={3.5875} pcbY={0.6350} width={1.6250} height={0.6500} /><smtpad portHints={["pin4"]} shape="rect" layer="top" pcbX={3.5875} pcbY={1.9050} width={1.6250} height={0.6500} /><smtpad portHints={["pin5"]} shape="rect" layer="top" pcbX={-3.5875} pcbY={1.9050} width={1.6250} height={0.6500} /><smtpad portHints={["pin6"]} shape="rect" layer="top" pcbX={-3.5875} pcbY={0.6350} width={1.6250} height={0.6500} /><smtpad portHints={["pin7"]} shape="rect" layer="top" pcbX={-3.5875} pcbY={-0.6350} width={1.6250} height={0.6500} /><smtpad portHints={["pin8"]} shape="rect" layer="top" pcbX={-3.5875} pcbY={-1.9050} width={1.6250} height={0.6500} /></footprint>} />
    <capacitor name="C20" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }} connections={{"pin1": "net.V3V3", "pin2": "net.GND"}} />
    <resistor name="R8" resistance="1k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C11702"] }} connections={{"pin1": "net.QSS", "pin2": "net.BOOT"}} />
    <chip name="SW1" manufacturerPartNumber="TS-1088-AR02016" supplierPartNumbers={{ jlcpcb: ["C720477"] }} connections={{"pin1": "net.BOOT", "pin2": "net.GND"}} footprint={<footprint><smtpad portHints={["pin1"]} shape="rect" layer="top" pcbX={-2.1849} pcbY={0.0000} width={1.2300} height={1.8600} /><smtpad portHints={["pin2"]} shape="rect" layer="top" pcbX={2.1849} pcbY={0.0000} width={1.2300} height={1.8600} /></footprint>} />
  </group>
)

const Sensors = () => (
  <group name="Sensors" subcircuit exposeNets routeRemaining autorouterVersion="latest" pack>
    <chip name="U7" manufacturerPartNumber="HP203B" supplierPartNumbers={{ jlcpcb: ["C138665"] }} connections={{"pin2": "net.GND", "pin3": "net.V3V3", "pin5": "net.SCL", "pin6": "net.SDA", "pin8": "net.V3V3"}} footprint={<footprint><smtpad portHints={["pin1"]} shape="rect" layer="top" pcbX={1.3501} pcbY={1.2997} width={0.5000} height={1.4000} /><smtpad portHints={["pin2"]} shape="rect" layer="top" pcbX={0.4507} pcbY={1.3998} width={0.5000} height={1.2000} /><smtpad portHints={["pin3"]} shape="rect" layer="top" pcbX={-0.4482} pcbY={1.3998} width={0.5000} height={1.2000} /><smtpad portHints={["pin4"]} shape="rect" layer="top" pcbX={-1.3499} pcbY={1.3998} width={0.5000} height={1.2000} /><smtpad portHints={["pin5"]} shape="rect" layer="top" pcbX={-1.3473} pcbY={-1.4000} width={0.5000} height={1.2000} /><smtpad portHints={["pin6"]} shape="rect" layer="top" pcbX={-0.4482} pcbY={-1.4000} width={0.5000} height={1.2000} /><smtpad portHints={["pin7"]} shape="rect" layer="top" pcbX={0.4507} pcbY={-1.4000} width={0.5000} height={1.2000} /><smtpad portHints={["pin8"]} shape="rect" layer="top" pcbX={1.3501} pcbY={-1.4000} width={0.5000} height={1.2000} /></footprint>} />
    <capacitor name="C23" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }} connections={{"pin1": "net.V3V3", "pin2": "net.GND"}} />
    <chip name="U8" manufacturerPartNumber="LIS2DW12TR-MS" supplierPartNumbers={{ jlcpcb: ["C50385411"] }} connections={{"pin1": "net.V3V3", "pin2": "net.SDA", "pin3": "net.V3V3", "pin4": "net.GND", "pin7": "net.V3V3", "pin8": "net.GND", "pin9": "net.GND", "pin10": "net.V3V3", "pin12": "net.SCL"}} footprint={<footprint><smtpad portHints={["pin1"]} shape="rect" layer="top" pcbX={-0.7625} pcbY={0.7500} width={0.3750} height={0.3500} /><smtpad portHints={["pin2"]} shape="rect" layer="top" pcbX={-0.7625} pcbY={0.2500} width={0.3750} height={0.3500} /><smtpad portHints={["pin3"]} shape="rect" layer="top" pcbX={-0.7625} pcbY={-0.2500} width={0.3750} height={0.3500} /><smtpad portHints={["pin4"]} shape="rect" layer="top" pcbX={-0.7625} pcbY={-0.7500} width={0.3750} height={0.3500} /><smtpad portHints={["pin5"]} shape="rect" layer="top" pcbX={-0.2500} pcbY={-0.7625} width={0.3500} height={0.3750} /><smtpad portHints={["pin6"]} shape="rect" layer="top" pcbX={0.2500} pcbY={-0.7625} width={0.3500} height={0.3750} /><smtpad portHints={["pin7"]} shape="rect" layer="top" pcbX={0.7625} pcbY={-0.7500} width={0.3750} height={0.3500} /><smtpad portHints={["pin8"]} shape="rect" layer="top" pcbX={0.7625} pcbY={-0.2500} width={0.3750} height={0.3500} /><smtpad portHints={["pin9"]} shape="rect" layer="top" pcbX={0.7625} pcbY={0.2500} width={0.3750} height={0.3500} /><smtpad portHints={["pin10"]} shape="rect" layer="top" pcbX={0.7625} pcbY={0.7500} width={0.3750} height={0.3500} /><smtpad portHints={["pin11"]} shape="rect" layer="top" pcbX={0.2500} pcbY={0.7625} width={0.3500} height={0.3750} /><smtpad portHints={["pin12"]} shape="rect" layer="top" pcbX={-0.2500} pcbY={0.7625} width={0.3500} height={0.3750} /></footprint>} />
    <capacitor name="C24" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }} connections={{"pin1": "net.V3V3", "pin2": "net.GND"}} />
    <chip name="U9" manufacturerPartNumber="SHT40-AD1B-R3" supplierPartNumbers={{ jlcpcb: ["C2848306"] }} connections={{"pin1": "net.SDA", "pin2": "net.SCL", "pin3": "net.V3V3", "pin4": "net.GND"}} footprint={<footprint><smtpad portHints={["pin1"]} shape="rect" layer="top" pcbX={-0.7000} pcbY={0.4000} width={0.5000} height={0.3000} /><smtpad portHints={["pin2"]} shape="rect" layer="top" pcbX={-0.7000} pcbY={-0.4000} width={0.5000} height={0.3000} /><smtpad portHints={["pin3"]} shape="rect" layer="top" pcbX={0.7000} pcbY={-0.4000} width={0.5000} height={0.3000} /><smtpad portHints={["pin4"]} shape="rect" layer="top" pcbX={0.7000} pcbY={0.4000} width={0.5000} height={0.3000} /></footprint>} />
    <capacitor name="C25" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }} connections={{"pin1": "net.V3V3", "pin2": "net.GND"}} />
    <chip name="U19" manufacturerPartNumber="LTR-308ALS-01" supplierPartNumbers={{ jlcpcb: ["C492382"] }} connections={{"pin1": "net.V3V3", "pin3": "net.GND", "pin4": "net.SCL", "pin6": "net.SDA"}} footprint={<footprint><smtpad portHints={["pin1"]} shape="rect" layer="top" pcbX={-0.6500} pcbY={-0.9500} width={0.3500} height={0.8000} /><smtpad portHints={["pin2"]} shape="rect" layer="top" pcbX={0.0000} pcbY={-0.9500} width={0.3500} height={0.8000} /><smtpad portHints={["pin3"]} shape="rect" layer="top" pcbX={0.6500} pcbY={-0.9500} width={0.3500} height={0.8000} /><smtpad portHints={["pin4"]} shape="rect" layer="top" pcbX={0.6500} pcbY={0.9500} width={0.3500} height={0.8000} /><smtpad portHints={["pin5"]} shape="rect" layer="top" pcbX={0.0000} pcbY={0.9500} width={0.3500} height={0.8000} /><smtpad portHints={["pin6"]} shape="rect" layer="top" pcbX={-0.6500} pcbY={0.9500} width={0.3500} height={0.8000} /></footprint>} />
    <capacitor name="C26" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }} connections={{"pin1": "net.V3V3", "pin2": "net.GND"}} />
    <chip name="J7" manufacturerPartNumber="SM04B-SRSS-TB(LF)(SN)" supplierPartNumbers={{ jlcpcb: ["C160404"] }} connections={{"pin1": "net.GND", "pin2": "net.V3V3", "pin3": "net.SDA", "pin4": "net.SCL", "pin5": "net.GND", "pin6": "net.GND"}} footprint={<footprint><smtpad portHints={["pin1"]} shape="rect" layer="top" pcbX={2.0000} pcbY={1.5000} width={1.5500} height={0.6000} /><smtpad portHints={["pin2"]} shape="rect" layer="top" pcbX={2.0000} pcbY={0.5000} width={1.5500} height={0.6000} /><smtpad portHints={["pin3"]} shape="rect" layer="top" pcbX={2.0000} pcbY={-0.5000} width={1.5500} height={0.6000} /><smtpad portHints={["pin4"]} shape="rect" layer="top" pcbX={2.0000} pcbY={-1.5000} width={1.5500} height={0.6000} /><smtpad portHints={["pin5"]} shape="rect" layer="top" pcbX={-1.8750} pcbY={2.8000} width={1.8000} height={1.2000} /><smtpad portHints={["pin6"]} shape="rect" layer="top" pcbX={-1.8750} pcbY={-2.8000} width={1.8000} height={1.2000} /></footprint>} />
  </group>
)

const TileTemperature = () => (
  <group name="TileTemperature" subcircuit exposeNets routeRemaining autorouterVersion="latest" pack>
    <chip name="J5" manufacturerPartNumber="SM04B-SRSS-TB(LF)(SN)" supplierPartNumbers={{ jlcpcb: ["C160404"] }} connections={{"pin1": "net.NTC0", "pin2": "net.NTC1", "pin3": "net.NTC2", "pin4": "net.GND", "pin5": "net.GND", "pin6": "net.GND"}} footprint={<footprint><smtpad portHints={["pin1"]} shape="rect" layer="top" pcbX={2.0000} pcbY={1.5000} width={1.5500} height={0.6000} /><smtpad portHints={["pin2"]} shape="rect" layer="top" pcbX={2.0000} pcbY={0.5000} width={1.5500} height={0.6000} /><smtpad portHints={["pin3"]} shape="rect" layer="top" pcbX={2.0000} pcbY={-0.5000} width={1.5500} height={0.6000} /><smtpad portHints={["pin4"]} shape="rect" layer="top" pcbX={2.0000} pcbY={-1.5000} width={1.5500} height={0.6000} /><smtpad portHints={["pin5"]} shape="rect" layer="top" pcbX={-1.8750} pcbY={2.8000} width={1.8000} height={1.2000} /><smtpad portHints={["pin6"]} shape="rect" layer="top" pcbX={-1.8750} pcbY={-2.8000} width={1.8000} height={1.2000} /></footprint>} />
    <resistor name="R17" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }} connections={{"pin1": "net.V3V3A", "pin2": "net.NTC0"}} />
    <capacitor name="C27" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }} connections={{"pin1": "net.NTC0", "pin2": "net.GND"}} />
    <resistor name="R18" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }} connections={{"pin1": "net.V3V3A", "pin2": "net.NTC1"}} />
    <capacitor name="C28" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }} connections={{"pin1": "net.NTC1", "pin2": "net.GND"}} />
    <resistor name="R19" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }} connections={{"pin1": "net.V3V3A", "pin2": "net.NTC2"}} />
    <capacitor name="C29" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }} connections={{"pin1": "net.NTC2", "pin2": "net.GND"}} />
  </group>
)

const PhonePort = () => (
  <group name="PhonePort" subcircuit exposeNets routeRemaining autorouterVersion="latest" pack>
    <chip name="J9" manufacturerPartNumber="TYPE-C 16PIN 2MD(073)" supplierPartNumbers={{ jlcpcb: ["C2765186"] }} connections={{"pin1": "net.GND", "pin2": "net.PHONE_5V", "pin3": "net.PCC1", "pin4": "net.PDP", "pin5": "net.PDM", "pin7": "net.PHONE_5V", "pin8": "net.GND", "pin9": "net.GND", "pin10": "net.PHONE_5V", "pin11": "net.PCC2", "pin12": "net.PDP", "pin13": "net.PDM", "pin15": "net.PHONE_5V", "pin16": "net.GND", "pin17": "net.GND", "pin18": "net.GND", "pin19": "net.GND", "pin20": "net.GND"}} footprint={<footprint><smtpad portHints={["pin1"]} shape="rect" layer="top" pcbX={-3.2000} pcbY={2.4150} width={0.5500} height={1.0200} /><smtpad portHints={["pin2"]} shape="rect" layer="top" pcbX={-2.3999} pcbY={2.3750} width={0.5500} height={1.1000} /><smtpad portHints={["pin3"]} shape="rect" layer="top" pcbX={-1.2498} pcbY={2.3750} width={0.3000} height={1.1000} /><smtpad portHints={["pin4"]} shape="rect" layer="top" pcbX={-0.2501} pcbY={2.3750} width={0.3000} height={1.1000} /><smtpad portHints={["pin5"]} shape="rect" layer="top" pcbX={0.2501} pcbY={2.3750} width={0.3000} height={1.1000} /><smtpad portHints={["pin6"]} shape="rect" layer="top" pcbX={1.2501} pcbY={2.3750} width={0.3000} height={1.1000} /><smtpad portHints={["pin7"]} shape="rect" layer="top" pcbX={2.4002} pcbY={2.3750} width={0.5500} height={1.1000} /><smtpad portHints={["pin8"]} shape="rect" layer="top" pcbX={3.2000} pcbY={2.4150} width={0.5500} height={1.0200} /><smtpad portHints={["pin9"]} shape="rect" layer="top" pcbX={3.2000} pcbY={2.4150} width={0.5500} height={1.0200} /><smtpad portHints={["pin10"]} shape="rect" layer="top" pcbX={2.4002} pcbY={2.3750} width={0.5500} height={1.1000} /><smtpad portHints={["pin11"]} shape="rect" layer="top" pcbX={1.7502} pcbY={2.3750} width={0.3000} height={1.1000} /><smtpad portHints={["pin12"]} shape="rect" layer="top" pcbX={0.7499} pcbY={2.3750} width={0.3000} height={1.1000} /><smtpad portHints={["pin13"]} shape="rect" layer="top" pcbX={-0.7499} pcbY={2.3750} width={0.3000} height={1.1000} /><smtpad portHints={["pin14"]} shape="rect" layer="top" pcbX={-1.7499} pcbY={2.3750} width={0.3000} height={1.1000} /><smtpad portHints={["pin15"]} shape="rect" layer="top" pcbX={-2.3999} pcbY={2.3750} width={0.5500} height={1.1000} /><smtpad portHints={["pin16"]} shape="rect" layer="top" pcbX={-3.2000} pcbY={2.4150} width={0.5500} height={1.0200} /><platedhole portHints={["pin17"]} shape="pill" pcbX={-4.3250} pcbY={1.8251} holeWidth={0.600} holeHeight={1.300} outerWidth={1.100} outerHeight={1.900} /><platedhole portHints={["pin18"]} shape="pill" pcbX={-4.3250} pcbY={-2.3750} holeWidth={0.600} holeHeight={1.000} outerWidth={1.200} outerHeight={1.600} /><platedhole portHints={["pin19"]} shape="pill" pcbX={4.3250} pcbY={1.8251} holeWidth={0.600} holeHeight={1.300} outerWidth={1.100} outerHeight={1.900} /><platedhole portHints={["pin20"]} shape="pill" pcbX={4.3250} pcbY={-2.3750} holeWidth={0.600} holeHeight={1.000} outerWidth={1.200} outerHeight={1.600} /><hole pcbX={-2.8899} pcbY={1.3049} diameter={0.700} /><hole pcbX={2.8901} pcbY={1.3049} diameter={0.700} /></footprint>} />
    <chip name="U5" manufacturerPartNumber="USBLC6-2SC6" footprint="sot23" supplierPartNumbers={{ jlcpcb: ["C2687116"] }} connections={{"pin1": "net.PDM", "pin6": "net.PDM", "pin3": "net.PDP", "pin4": "net.PDP", "pin5": "net.PHONE_5V", "pin2": "net.GND"}} />
    <resistor name="R9" resistance="27" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C384351"] }} connections={{"pin1": "net.UDM", "pin2": "net.PDM"}} />
    <resistor name="R10" resistance="27" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C384351"] }} connections={{"pin1": "net.UDP", "pin2": "net.PDP"}} />
    <chip name="U6" manufacturerPartNumber="SY6280AAC" footprint="sot23_5" supplierPartNumbers={{ jlcpcb: ["C55136"] }} connections={{"pin1": "net.PHONE_5V", "pin2": "net.GND", "pin3": "net.PHONE_ISET", "pin4": "net.PHONE_EN", "pin5": "net.V5V"}} />
    <resistor name="R11" resistance="3.9k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C51721"] }} connections={{"pin1": "net.PHONE_ISET", "pin2": "net.GND"}} />
    <resistor name="R12" resistance="100k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25741"] }} connections={{"pin1": "net.PHONE_EN", "pin2": "net.GND"}} />
    <capacitor name="C21" capacitance="10uF" footprint="0805" supplierPartNumbers={{ jlcpcb: ["C15850"] }} connections={{"pin1": "net.V5V", "pin2": "net.GND"}} />
    <capacitor name="C22" capacitance="10uF" footprint="0805" supplierPartNumbers={{ jlcpcb: ["C15850"] }} connections={{"pin1": "net.PHONE_5V", "pin2": "net.GND"}} />
    <resistor name="R13" resistance="39k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25783"] }} connections={{"pin1": "net.V3V3", "pin2": "net.PCC1"}} />
    <resistor name="R14" resistance="18k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25762"] }} connections={{"pin1": "net.PB1", "pin2": "net.PCC1"}} />
    <resistor name="R15" resistance="39k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25783"] }} connections={{"pin1": "net.V3V3", "pin2": "net.PCC2"}} />
    <resistor name="R16" resistance="18k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25762"] }} connections={{"pin1": "net.PB2", "pin2": "net.PCC2"}} />
  </group>
)

const BiasSupply = () => (
  <group name="BiasSupply" subcircuit exposeNets routeRemaining autorouterVersion="latest" pack>
    <chip name="F1" manufacturerPartNumber="BSMD0805-020-9V" footprint="0805" supplierPartNumbers={{ jlcpcb: ["C883102"] }} connections={{"pin1": "net.V5V", "pin2": "net.V5VB"}} />
    <chip name="U10" manufacturerPartNumber="MC34063ADR" footprint="soic8" supplierPartNumbers={{ jlcpcb: ["C100023"] }} connections={{"pin1": "net.V5VB", "pin2": "net.HV_DRV", "pin3": "net.HV_CT", "pin4": "net.GND", "pin5": "net.HV_FB", "pin6": "net.V5VB", "pin7": "net.HV_IPK", "pin8": "net.V5VB"}} />
    <capacitor name="C30" capacitance="10uF" footprint="0805" supplierPartNumbers={{ jlcpcb: ["C15850"] }} connections={{"pin1": "net.V5VB", "pin2": "net.GND"}} />
    <capacitor name="C31" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }} connections={{"pin1": "net.V5VB", "pin2": "net.GND"}} />
    <capacitor name="C32" capacitance="470pF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1537"] }} connections={{"pin1": "net.HV_CT", "pin2": "net.GND"}} />
    <resistor name="R20" resistance="2.2" footprint="0805" supplierPartNumbers={{ jlcpcb: ["C17521"] }} connections={{"pin1": "net.V5VB", "pin2": "net.HV_IPK"}} />
    <chip name="L1" manufacturerPartNumber="SMNR4018-151MT" supplierPartNumbers={{ jlcpcb: ["C135260"] }} connections={{"pin1": "net.HV_IPK", "pin2": "net.HV_SW"}} footprint={<footprint><smtpad portHints={["pin1"]} shape="rect" layer="top" pcbX={1.5000} pcbY={0.0000} width={1.1000} height={3.7000} /><smtpad portHints={["pin2"]} shape="rect" layer="top" pcbX={-1.5000} pcbY={0.0000} width={1.1000} height={3.7000} /></footprint>} />
    <chip name="Q1" manufacturerPartNumber="BSS123LT1G" footprint="sot23" supplierPartNumbers={{ jlcpcb: ["C78755"] }} connections={{"pin1": "net.HV_GATE", "pin2": "net.GND", "pin3": "net.HV_SW"}} />
    <resistor name="R21" resistance="1k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C11702"] }} connections={{"pin1": "net.HV_DRV", "pin2": "net.GND"}} />
    <resistor name="R22" resistance="330" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25104"] }} connections={{"pin1": "net.HV_DRV", "pin2": "net.HV_GATE"}} />
    <chip name="D2" manufacturerPartNumber="LL4148" supplierPartNumbers={{ jlcpcb: ["C3015531"] }} connections={{"pin1": "net.HV_RAW", "pin2": "net.HV_SW"}} footprint={<footprint><smtpad portHints={["pin1"]} shape="rect" layer="top" pcbX={1.7500} pcbY={0.0000} width={1.3000} height={1.7000} /><smtpad portHints={["pin2"]} shape="rect" layer="top" pcbX={-1.7500} pcbY={0.0000} width={1.3000} height={1.7000} /></footprint>} />
    <capacitor name="C33" capacitance="1uF" footprint="1206" supplierPartNumbers={{ jlcpcb: ["C396779"] }} connections={{"pin1": "net.HV_RAW", "pin2": "net.GND"}} />
    <capacitor name="C34" capacitance="100nF" footprint="0805" supplierPartNumbers={{ jlcpcb: ["C28233"] }} connections={{"pin1": "net.HV_RAW", "pin2": "net.GND"}} />
    <resistor name="R23" resistance="10k" footprint="0805" supplierPartNumbers={{ jlcpcb: ["C17414"] }} connections={{"pin1": "net.HV_RAW", "pin2": "net.HV"}} />
    <capacitor name="C35" capacitance="1uF" footprint="1206" supplierPartNumbers={{ jlcpcb: ["C396779"] }} connections={{"pin1": "net.HV", "pin2": "net.GND"}} />
    <resistor name="R24" resistance="510k" footprint="0805" supplierPartNumbers={{ jlcpcb: ["C17733"] }} connections={{"pin1": "net.HV_RAW", "pin2": "net.HV_FB_MID"}} />
    <resistor name="R25" resistance="510k" footprint="0805" supplierPartNumbers={{ jlcpcb: ["C17733"] }} connections={{"pin1": "net.HV_FB_MID", "pin2": "net.HV_FB"}} />
    <resistor name="R26" resistance="18k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25762"] }} connections={{"pin1": "net.HV_FB", "pin2": "net.GND"}} />
    <resistor name="R27" resistance="1M" footprint="0805" supplierPartNumbers={{ jlcpcb: ["C17514"] }} connections={{"pin1": "net.HV", "pin2": "net.HV_MON_MID"}} />
    <resistor name="R28" resistance="1M" footprint="0805" supplierPartNumbers={{ jlcpcb: ["C17514"] }} connections={{"pin1": "net.HV_MON_MID", "pin2": "net.HV_MON"}} />
    <resistor name="R29" resistance="75k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25798"] }} connections={{"pin1": "net.HV_MON", "pin2": "net.GND"}} />
    <capacitor name="C36" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }} connections={{"pin1": "net.HV_MON", "pin2": "net.GND"}} />
    <resistor name="R30" resistance="100k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25741"] }} connections={{"pin1": "net.HV_TRIM", "pin2": "net.HV_FB"}} />
    <capacitor name="C37" capacitance="1uF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C52923"] }} connections={{"pin1": "net.HV_TRIM", "pin2": "net.GND"}} />
    <resistor name="R31" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }} connections={{"pin1": "net.HV_PWM", "pin2": "net.HV_TRIM"}} />
    <resistor name="R32" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }} connections={{"pin1": "net.V3V3", "pin2": "net.HV_PWM"}} />
    <chip name="D3" manufacturerPartNumber="LL4148" supplierPartNumbers={{ jlcpcb: ["C3015531"] }} connections={{"pin1": "net.HV_FB", "pin2": "net.HV_OFF"}} footprint={<footprint><smtpad portHints={["pin1"]} shape="rect" layer="top" pcbX={-1.7500} pcbY={0.0000} width={1.3000} height={1.7000} /><smtpad portHints={["pin2"]} shape="rect" layer="top" pcbX={1.7500} pcbY={0.0000} width={1.3000} height={1.7000} /></footprint>} />
    <resistor name="R33" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }} connections={{"pin1": "net.V3V3", "pin2": "net.HV_OFF"}} />
    <chip name="Q2" manufacturerPartNumber="BSS123LT1G" footprint="sot23" supplierPartNumbers={{ jlcpcb: ["C78755"] }} connections={{"pin1": "net.HV_EN", "pin2": "net.GND", "pin3": "net.HV_OFF"}} />
    <resistor name="R34" resistance="100k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25741"] }} connections={{"pin1": "net.HV_EN", "pin2": "net.GND"}} />
    <chip name="TP9" manufacturerPartNumber="HV" supplierPartNumbers={{ jlcpcb: ["TP"] }} connections={{"pin1": "net.HV"}} footprint={<footprint><smtpad portHints={["pin1"]} shape="rect" layer="bottom" pcbX={0.0000} pcbY={0.0000} width={1.4928} height={1.4928} /></footprint>} />
    <resistor name="R35" resistance="1M" footprint="0805" supplierPartNumbers={{ jlcpcb: ["C17514"] }} connections={{"pin1": "net.HV_RAW", "pin2": "net.HV_LIM_MID"}} />
    <resistor name="R36" resistance="1M" footprint="0805" supplierPartNumbers={{ jlcpcb: ["C17514"] }} connections={{"pin1": "net.HV_LIM_MID", "pin2": "net.HV_LIM"}} />
    <resistor name="R37" resistance="75k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25798"] }} connections={{"pin1": "net.HV_LIM", "pin2": "net.GND"}} />
    <capacitor name="C38" capacitance="470pF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1537"] }} connections={{"pin1": "net.HV_LIM", "pin2": "net.GND"}} />
    <chip name="U18" manufacturerPartNumber="LMV321IDBVR" footprint="sot23_5" supplierPartNumbers={{ jlcpcb: ["C7972"] }} connections={{"pin1": "net.HV_LIM", "pin2": "net.GND", "pin3": "net.V3V3A", "pin4": "net.HV_STOP", "pin5": "net.V5V"}} />
    <capacitor name="C39" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }} connections={{"pin1": "net.V5V", "pin2": "net.GND"}} />
    <chip name="Q3" manufacturerPartNumber="BSS123LT1G" footprint="sot23" supplierPartNumbers={{ jlcpcb: ["C78755"] }} connections={{"pin1": "net.HV_STOP", "pin2": "net.GND", "pin3": "net.HV_GATE"}} />
  </group>
)

const Baseline = () => (
  <group name="Baseline" subcircuit exposeNets routeRemaining autorouterVersion="latest" pack>
    <resistor name="R38" resistance="12k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25752"] }} connections={{"pin1": "net.V3V3A", "pin2": "net.VREF_D"}} />
    <resistor name="R39" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }} connections={{"pin1": "net.VREF_D", "pin2": "net.GND"}} />
    <capacitor name="C40" capacitance="1uF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C52923"] }} connections={{"pin1": "net.VREF_D", "pin2": "net.GND"}} />
    <chip name="U11" manufacturerPartNumber="LMV321IDBVR" footprint="sot23_5" supplierPartNumbers={{ jlcpcb: ["C7972"] }} connections={{"pin1": "net.VREF_D", "pin2": "net.GND", "pin3": "net.VREF", "pin4": "net.VREF", "pin5": "net.V3V3A"}} />
    <capacitor name="C41" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }} connections={{"pin1": "net.V3V3A", "pin2": "net.GND"}} />
    <chip name="TP10" manufacturerPartNumber="VREF" supplierPartNumbers={{ jlcpcb: ["TP"] }} connections={{"pin1": "net.VREF"}} footprint={<footprint><smtpad portHints={["pin1"]} shape="rect" layer="bottom" pcbX={0.0000} pcbY={0.0000} width={1.4928} height={1.4928} /></footprint>} />
    <resistor name="R40" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }} connections={{"pin1": "net.INJ", "pin2": "net.INJ_D"}} />
    <resistor name="R41" resistance="1k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C11702"] }} connections={{"pin1": "net.INJ_D", "pin2": "net.GND"}} />
  </group>
)

const Channel = ({ i }: { i: number }) => (
  <group name={`Channel${i}`} subcircuit exposeNets routeRemaining autorouterVersion="latest" pack>
    <chip name={`J2_${i}`} manufacturerPartNumber="U.FL-R-SMT-1(80)" supplierPartNumbers={{ jlcpcb: ["C88374"] }} connections={{"pin1": `net.SIG${i}`, "pin2": `net.HVJ${i}`, "pin3": `net.HVJ${i}`}} footprint={<footprint><smtpad portHints={["pin1"]} shape="rect" layer="top" pcbX={0.0000} pcbY={-1.5250} width={1.0000} height={1.0500} /><smtpad portHints={["pin2"]} shape="rect" layer="top" pcbX={-1.4750} pcbY={0.0000} width={1.0500} height={2.2000} /><smtpad portHints={["pin3"]} shape="rect" layer="top" pcbX={1.4750} pcbY={0.0000} width={1.0500} height={2.2000} /></footprint>} />
    <resistor name={`R42_${i}`} resistance="47k" footprint="0805" supplierPartNumbers={{ jlcpcb: ["C17713"] }} connections={{"pin1": "net.HV", "pin2": `net.HVJ${i}`}} />
    <capacitor name={`C42_${i}`} capacitance="100nF" footprint="0805" supplierPartNumbers={{ jlcpcb: ["C28233"] }} connections={{"pin1": `net.HVJ${i}`, "pin2": "net.GND"}} />
    <chip name={`D4_${i}`} manufacturerPartNumber="BAV99,215" footprint="sot23" supplierPartNumbers={{ jlcpcb: ["C2500"] }} connections={{"pin1": "net.GND", "pin2": "net.V3V3A", "pin3": `net.SIG${i}`}} />
    <capacitor name={`C43_${i}`} capacitance="4.7pF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1569"] }} connections={{"pin1": `net.TIA${i}`, "pin2": `net.SIG${i}`}} />
    <resistor name={`R43_${i}`} resistance="39k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25783"] }} connections={{"pin1": `net.TIA${i}`, "pin2": `net.SIG${i}`}} />
    <capacitor name={`C44_${i}`} capacitance="1pF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1550"] }} connections={{"pin1": "net.INJ_D", "pin2": `net.SIG${i}`}} />
    <chip name={`U12_${i}`} manufacturerPartNumber="GS8051-TR" footprint="sot23_5" supplierPartNumbers={{ jlcpcb: ["C157721"] }} connections={{"pin1": `net.TIA${i}`, "pin2": "net.GND", "pin3": `net.VREF${i}`, "pin4": `net.SIG${i}`, "pin5": "net.V3V3A"}} />
    <capacitor name={`C45_${i}`} capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }} connections={{"pin1": "net.V3V3A", "pin2": "net.GND"}} />
    <capacitor name={`C46_${i}`} capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }} connections={{"pin1": `net.VREF${i}`, "pin2": "net.GND"}} />
    <resistor name={`R44_${i}`} resistance="330" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25104"] }} connections={{"pin1": "net.VREF", "pin2": `net.VREF${i}`}} />
    <chip name={`U13_${i}`} manufacturerPartNumber="LMV7219M5/TR" footprint="sot23_5" supplierPartNumbers={{ jlcpcb: ["C20613263"] }} connections={{"pin1": `net.CMP${i}`, "pin2": "net.GND", "pin3": `net.VTH${i}`, "pin4": `net.TIA${i}`, "pin5": "net.V3V3A"}} />
    <capacitor name={`C47_${i}`} capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }} connections={{"pin1": "net.V3V3A", "pin2": "net.GND"}} />
    <capacitor name={`C48_${i}`} capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }} connections={{"pin1": `net.VTH${i}`, "pin2": "net.GND"}} />
    <resistor name={`R45_${i}`} resistance="1k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C11702"] }} connections={{"pin1": "net.VREF", "pin2": `net.VTH${i}`}} />
    <resistor name={`R46_${i}`} resistance="6.8k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25917"] }} connections={{"pin1": `net.VPWMF${i}`, "pin2": `net.VTH${i}`}} />
    <capacitor name={`C49_${i}`} capacitance="1uF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C52923"] }} connections={{"pin1": `net.VPWMF${i}`, "pin2": "net.GND"}} />
    <resistor name={`R47_${i}`} resistance="3.3k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25890"] }} connections={{"pin1": `net.VPWM${i}`, "pin2": `net.VPWMF${i}`}} />
    <resistor name={`R48_${i}`} resistance="27" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C384351"] }} connections={{"pin1": `net.CMP${i}`, "pin2": `net.HIT${i}`}} />
    <chip name={`TP11_${i}`} manufacturerPartNumber="TIA0" supplierPartNumbers={{ jlcpcb: ["TP"] }} connections={{"pin1": `net.TIA${i}`}} footprint={<footprint><smtpad portHints={["pin1"]} shape="rect" layer="top" pcbX={0.0000} pcbY={0.0000} width={0.9914} height={0.9914} /></footprint>} />
    <chip name={`TP12_${i}`} manufacturerPartNumber="HVJ0" supplierPartNumbers={{ jlcpcb: ["TP"] }} connections={{"pin1": `net.HVJ${i}`}} footprint={<footprint><smtpad portHints={["pin1"]} shape="rect" layer="bottom" pcbX={0.0000} pcbY={0.0000} width={1.4928} height={1.4928} /></footprint>} />
    <chip name={`Q4_${i}`} manufacturerPartNumber="MMBT5551LT3G" footprint="sot23" supplierPartNumbers={{ jlcpcb: ["C152516"] }} connections={{"pin1": `net.TRIMF${i}`, "pin2": `net.TRIME${i}`, "pin3": `net.HVJ${i}`}} />
    <resistor name={`R49_${i}`} resistance="22k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25768"] }} connections={{"pin1": `net.TRIME${i}`, "pin2": "net.GND"}} />
    <resistor name={`R50_${i}`} resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }} connections={{"pin1": `net.TRIM${i}`, "pin2": `net.TRIMF${i}`}} />
    <capacitor name={`C50_${i}`} capacitance="1uF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C52923"] }} connections={{"pin1": `net.TRIMF${i}`, "pin2": "net.GND"}} />
  </group>
)

// Written by generate.py. Do not edit.
export default () => (
  <board layers={4} thickness="1.6mm" borderRadius="3mm" schematicDisabled routeRemaining autorouterVersion="latest"
    minTraceWidth="0.15mm" minTraceToPadEdgeClearance="0.13mm" minViaHoleDiameter="0.3mm" minViaPadDiameter="0.5mm" minBoardEdgeClearance="0.3mm">
    <net name="V1V1" />
    <net name="V3V3" isPowerNet />
    <net name="V3V3A" isPowerNet />
    <net name="V5V" isPowerNet nominalTraceWidth="0.4mm" minTraceClearance="0.15mm" />
    <net name="V5VB" nominalTraceWidth="0.4mm" minTraceClearance="0.15mm" />
    <net name="BOOT" />
    <net name="CC1" />
    <net name="CC2" />
    <net name="CMP0" />
    <net name="CMP1" />
    <net name="CMP2" />
    <net name="GND" isGroundNet />
    <net name="HIT0" />
    <net name="HIT1" />
    <net name="HIT2" />
    <net name="HV" nominalTraceWidth="0.25mm" minTraceClearance="0.4mm" />
    <net name="HVJ0" nominalTraceWidth="0.25mm" minTraceClearance="0.4mm" />
    <net name="HVJ1" nominalTraceWidth="0.25mm" minTraceClearance="0.4mm" />
    <net name="HVJ2" nominalTraceWidth="0.25mm" minTraceClearance="0.4mm" />
    <net name="HV_CT" />
    <net name="HV_DRV" />
    <net name="HV_EN" />
    <net name="HV_FB" />
    <net name="HV_FB_MID" nominalTraceWidth="0.25mm" minTraceClearance="0.4mm" />
    <net name="HV_GATE" />
    <net name="HV_IPK" nominalTraceWidth="0.4mm" minTraceClearance="0.15mm" />
    <net name="HV_LIM" />
    <net name="HV_LIM_MID" nominalTraceWidth="0.25mm" minTraceClearance="0.4mm" />
    <net name="HV_MON" />
    <net name="HV_MON_MID" nominalTraceWidth="0.25mm" minTraceClearance="0.4mm" />
    <net name="HV_OFF" />
    <net name="HV_PWM" />
    <net name="HV_RAW" nominalTraceWidth="0.25mm" minTraceClearance="0.4mm" />
    <net name="HV_STOP" />
    <net name="HV_SW" nominalTraceWidth="0.25mm" minTraceClearance="0.4mm" />
    <net name="HV_TRIM" />
    <net name="INJ" />
    <net name="INJ_D" />
    <net name="LED" />
    <net name="LED_A" />
    <net name="NTC0" />
    <net name="NTC1" />
    <net name="NTC2" />
    <net name="PB1" />
    <net name="PB2" />
    <net name="PCC1" />
    <net name="PCC2" />
    <net name="PDM" />
    <net name="PDP" />
    <net name="PHONE_5V" nominalTraceWidth="0.4mm" minTraceClearance="0.15mm" />
    <net name="PHONE_EN" />
    <net name="PHONE_ISET" />
    <net name="QCK" />
    <net name="QD0" />
    <net name="QD1" />
    <net name="QD2" />
    <net name="QD3" />
    <net name="QSS" />
    <net name="RUN" />
    <net name="SCL" />
    <net name="SDA" />
    <net name="SIG0" />
    <net name="SIG1" />
    <net name="SIG2" />
    <net name="SWCLK" />
    <net name="SWDIO" />
    <net name="TIA0" />
    <net name="TIA1" />
    <net name="TIA2" />
    <net name="TRIM0" />
    <net name="TRIM1" />
    <net name="TRIM2" />
    <net name="TRIME0" />
    <net name="TRIME1" />
    <net name="TRIME2" />
    <net name="TRIMF0" />
    <net name="TRIMF1" />
    <net name="TRIMF2" />
    <net name="UDM" />
    <net name="UDP" />
    <net name="VPWM0" />
    <net name="VPWM1" />
    <net name="VPWM2" />
    <net name="VPWMF0" />
    <net name="VPWMF1" />
    <net name="VPWMF2" />
    <net name="VREF" />
    <net name="VREF0" />
    <net name="VREF1" />
    <net name="VREF2" />
    <net name="VREF_D" />
    <net name="VTH0" />
    <net name="VTH1" />
    <net name="VTH2" />
    <net name="XIN" />
    <net name="XO" />
    <net name="XOUT" />
    <Power />
    <Controller />
    <Sensors />
    <TileTemperature />
    <PhonePort />
    <BiasSupply />
    <Baseline />
    {[0, 1, 2].map(i => <Channel key={i} i={i} />)}
    <copperpour layer="inner1" connectsTo="net.GND" boardEdgeMargin="0.3mm" unbroken />
    <copperpour layer="top" connectsTo="net.GND" boardEdgeMargin="0.3mm" />
    <copperpour layer="bottom" connectsTo="net.GND" boardEdgeMargin="0.3mm" />
  </board>
)
