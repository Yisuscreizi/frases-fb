# -*- coding: utf-8 -*-
"""21 videos de la semana 20-26 dic 2026. Cada escena: 'en' = palabras del guion donde empieza (únicas)."""
V = []

def v(slug, hook, final, texto, escenas, post, yt):
    V.append(dict(slug=slug, hook=hook, final=final, texto=texto, escenas=escenas, post=post, yt=yt))

C = '#e63946'; VE = '#2a9d8f'; AZ = '#1d3557'; NE = '#2b2d42'; MO = '#6a4c93'; NA = '#f4a261'; AM = '#e9c46a'

# 1 Mercedes
v('mercedes_nina', ['MERCEDES-BENZ', 'ERA UNA NIÑA'], ['¿SABÍAS QUE MERCEDES', 'ERA UNA NIÑA?', '👧'],
  "Mercedes-Benz… se llama así por una niña de diez años. "
  "A finales del siglo diecinueve, un empresario rico llamado Emil Jellinek estaba obsesionado con los carros. "
  "Le compraba muchísimos a la fábrica Daimler y los corría en carreras en Francia. "
  "Pero no corría con su nombre: usaba un apodo, Mercedes, que era el nombre de su hija. "
  "Jellinek le pidió a Daimler un carro más bajo, más largo y más rápido que todos los demás, y prometió comprar un montón si se lo hacían. "
  "Lo hicieron, y en 1901 salió el carro que lo cambió todo. Le pusieron el nombre de la niña: Mercedes. "
  "Ganó carreras, se volvió famosísimo, y el nombre gustó tanto que la marca lo registró. "
  "Años después, Daimler se unió con la empresa de Karl Benz, y así nació Mercedes-Benz. "
  "La niña, Mercedes Jellinek, nunca manejó una empresa de carros… pero su nombre está en millones de ellos. "
  "Por eso, cuando ves la estrella en el cofre de un Mercedes, en el fondo también estás viendo el nombre de una niña que nunca imaginó lo famosa que iba a ser. ¿Tú sabías esta historia? Si te gustó, compártelo con alguien que maneje, y sígueme, porque todos los días subo una historia real así, de carros y de la calle.",
  [dict(en='Mercedes-Benz…', fondo='carretera', veh=[('modcar', 540, 1720, 1.3, NE)]),
   dict(en='A finales', fondo='ciudad_vieja', per=[(380, 'top', NE, 'happy', True)], badge=('1900', 'EMIL JELLINEK', 'empresario'), cards=[('💰', 'MILLONARIO', 'rico')]),
   dict(en='Le compraba', fondo='pista', veh=[('race', 540, 1600, 1.0, '#c0c0c0')], badge=('CARRERAS', 'FRANCIA', 'carreras'), cards=[('🏁', None, 'Francia.')]),
   dict(en='Pero no corría', fondo='casa', per=[(330, 'top', NE, 'happy', True), (700, 'girl', C, 'happy', False, 0.7)], bubble=('Le diré Mercedes', '👧', 'hija.')),
   dict(en='Jellinek le pidió', fondo='fabrica', per=[(300, 'top', NE, 'normal', True)], cards=[('⬇️', 'MÁS BAJO', 'bajo,'), ('🚀', 'MÁS RÁPIDO', 'rápido')]),
   dict(en='Lo hicieron,', fondo='pista', veh=[('race', 540, 1650, 1.2, '#e9ecef')], badge=('1901', 'MERCEDES', '1901'), boom='cambió'),
   dict(en='Ganó carreras,', fondo='pista', per=[(250, 'top', MO, 'happy', False), (820, 'lady', C, 'happy', False)], cards=[('🏆', 'FAMOSÍSIMO', 'famosísimo,')]),
   dict(en='Años después,', fondo='ciudad', badge=('DAIMLER + BENZ', '= MERCEDES-BENZ', 'Benz,'), veh=[('modcar', 540, 1720, 1.2, NE)]),
   dict(en='La niña, Mercedes', fondo='casa', per=[(540, 'girl', C, 'happy', False, 1.0)], cards=[('🚗', 'MILLONES DE CARROS', 'millones')])],
  "Mercedes-Benz se llama así por una NIÑA de 10 años 👧🚗 ¿Tú sabías? 👇 Sígueme para más historias así #mercedes #carros #historia #datoscuriosos #animacion",
  "Mercedes-Benz se llama así por una NIÑA 👧🚗 #shorts")

# 2 Ford vs Ferrari
v('ford_vs_ferrari', ['FERRARI HUMILLÓ A FORD', 'Y FORD SE VENGÓ'], ['¿EQUIPO FORD', 'O EQUIPO FERRARI?', '🏁'],
  "Ferrari humilló a Ford… y Ford se vengó de la forma más épica de la historia. "
  "En 1963, Henry Ford segundo quería ganar carreras, y decidió comprar Ferrari. "
  "Los abogados trabajaron semanas, el trato estaba casi listo… "
  "pero en el último momento, Enzo Ferrari leyó que Ford iba a controlar su equipo de carreras, y se levantó de la mesa. "
  "Dicen que hasta insultó a Ford antes de irse. "
  "Henry Ford segundo se enojó tanto que dio una orden: construyan un carro que le gane a Ferrari en Le Mans, la carrera de veinticuatro horas más famosa del mundo. "
  "Gastaron millones, fallaron los primeros años, los carros se descomponían. "
  "Pero en 1966, en Le Mans, los carros de Ford llegaron primero, segundo y tercero. "
  "Cruzaron la meta juntos, como foto para la historia. "
  "Y Ford siguió ganando esa carrera los siguientes años. "
  "Esta historia fue tan épica que en 2019 hicieron una película de Hollywood sobre ella, se llama Contra lo imposible, y ganó dos premios Óscar. ¿Tú eres equipo Ford o equipo Ferrari? Si te gustó, compártelo con alguien que maneje, y sígueme, porque todos los días subo una historia real así, de carros y de la calle.",
  [dict(en='Ferrari humilló', fondo='pista', veh=[('race', 330, 1650, 0.9, C), ('race', 760, 1780, 0.9, AZ)]),
   dict(en='En 1963,', fondo='oficina', per=[(400, 'top', AZ, 'happy', True)], badge=('1963', 'FORD', '1963,'), cards=[('🤝', 'COMPRAR FERRARI', 'comprar')]),
   dict(en='Los abogados', fondo='oficina', per=[(250, 'glasses', NE, 'normal', True), (800, 'glasses', NE, 'normal', False)], cards=[('📄', 'CASI LISTO', 'listo…')]),
   dict(en='pero en el último', fondo='oficina', per=[(300, 'top', AZ, 'shock', False), (800, 'glasses', C, 'normal', True)], badge=('¡NO!', None, 'levantó'), cards=[('🚪', None, 'mesa.')]),
   dict(en='Dicen que', fondo='oficina', per=[(800, 'glasses', C, 'normal', True)], bubble=('¡#@$%!', '🤬', 'insultó')),
   dict(en='Henry Ford segundo se', fondo='fabrica', per=[(380, 'top', AZ, 'shock', True)], bubble=('¡Gánenle a Ferrari!', '😡', 'orden:'), badge=('LE MANS', '24 HORAS', 'Mans,')),
   dict(en='Gastaron millones,', fondo='pista', veh=[('race', 540, 1650, 1.0, AZ)], boom='descomponían.', cards=[('💸', 'MILLONES', 'millones,')]),
   dict(en='Pero en 1966,', fondo='pista', veh=[('race', 300, 1500, 0.7, AZ), ('race', 600, 1650, 0.7, AZ), ('race', 860, 1800, 0.7, AZ)], badge=('1-2-3', 'LE MANS 1966', 'tercero.')),
   dict(en='Cruzaron la meta', fondo='pista', per=[(250, 'top', AZ, 'happy', True)], cards=[('📸', 'FOTO HISTÓRICA', 'foto'), ('🏆', None, 'historia.')]),
   dict(en='Y Ford siguió', fondo='pista', badge=('FORD', 'SIGUIÓ GANANDO', 'ganando'), veh=[('race', 540, 1700, 1.1, AZ)])],
  "Ferrari HUMILLÓ a Ford… y Ford se vengó de la forma más épica 🏁🔥 ¿Equipo Ford o equipo Ferrari? 👇 #ford #ferrari #carros #historia #animacion",
  "Ferrari humilló a Ford… y Ford se VENGÓ 🏁🔥 #shorts")

# 3 Lamborghini
v('lamborghini_tractores', ['LAMBORGHINI HACÍA', 'TRACTORES'], ['¿TÚ HUBIERAS', 'HECHO LO MISMO?', '🚜'],
  "Lamborghini existe… porque Enzo Ferrari se burló de un fabricante de tractores. "
  "Ferruccio Lamborghini se hizo rico en Italia haciendo tractores para el campo. "
  "Tenía dinero, y tenía varios Ferrari. "
  "Pero había un problema: el embrague de sus Ferrari se descomponía a cada rato. "
  "Cuenta la historia que fue a quejarse con el mismísimo Enzo Ferrari, y Enzo le contestó algo así como: tú dedícate a tus tractores, y déjame los carros de lujo a mí. "
  "Ferruccio se fue furioso. "
  "Abrió su Ferrari y descubrió que el embrague era casi igual al de sus tractores, pero se lo cobraban muchísimo más caro. "
  "Ahí decidió algo: voy a hacer un carro mejor que un Ferrari. "
  "En 1963 fundó Automobili Lamborghini, y pocos años después sacó el Miura, uno de los superdeportivos más hermosos de la historia. "
  "Y por eso hoy, Lamborghini y Ferrari son rivales a muerte. "
  "Y lo más curioso: Ferruccio nunca dejó los tractores, y hoy todavía existen tractores con el nombre Lamborghini. Así que sí, puedes tener un Lamborghini… para sembrar. ¿Tú hubieras hecho lo mismo? Si te gustó, compártelo con alguien que maneje, y sígueme, porque todos los días subo una historia real así, de carros y de la calle.",
  [dict(en='Lamborghini existe…', fondo='campo', veh=[('tractor', 540, 1700, 1.3, '#f2c94c')]),
   dict(en='Ferruccio Lamborghini', fondo='campo', per=[(250, 'cap', VE, 'happy', True)], veh=[('tractor', 720, 1650, 0.9, '#f2c94c')], badge=('ITALIA', 'TRACTORES', 'tractores')),
   dict(en='Tenía dinero,', fondo='casa', veh=[('race', 540, 1700, 1.0, C)], cards=[('💰', None, 'dinero,'), ('🐎', 'FERRARI', 'Ferrari.')]),
   dict(en='Pero había', fondo='casa', veh=[('race', 540, 1700, 1.0, C)], boom='descomponía', cards=[('🔧', 'SE DESCOMPONÍA', 'embrague')]),
   dict(en='Cuenta la historia', fondo='fabrica', per=[(260, 'cap', VE, 'normal', False), (800, 'glasses', C, 'happy', True)], bubble=('Tú dedícate a tus tractores', '😏', 'tractores,')),
   dict(en='Ferruccio se fue', fondo='fabrica', per=[(540, 'cap', VE, 'shock', True)], cards=[('😡', 'FURIOSO', 'furioso.')]),
   dict(en='Abrió su Ferrari', fondo='taller', veh=[('race', 600, 1650, 0.9, C)], per=[(220, 'cap', VE, 'shock', False)], cards=[('🚜', 'IGUAL AL DE SUS TRACTORES', 'igual'), ('💸', 'MÁS CARO', 'caro.')]),
   dict(en='Ahí decidió', fondo='taller', per=[(400, 'cap', VE, 'happy', True)], bubble=('¡Haré uno mejor!', '💪', 'mejor')),
   dict(en='En 1963', fondo='pista', veh=[('race', 540, 1700, 1.2, '#f2c94c')], badge=('1963', 'LAMBORGHINI', '1963'), cards=[('🐂', 'MIURA', 'Miura,')]),
   dict(en='Y por eso', fondo='pista', veh=[('race', 330, 1650, 0.8, '#f2c94c'), ('race', 760, 1780, 0.8, C)], badge=('RIVALES', 'A MUERTE', 'rivales'))],
  "Lamborghini existe porque Ferrari se BURLÓ de un hacedor de tractores 🚜😏 ¿Tú hubieras hecho lo mismo? 👇 #lamborghini #ferrari #carros #historia #animacion",
  "Lamborghini existe porque Ferrari se BURLÓ de él 🚜🐂 #shorts")

# 4 Tesla
v('tesla_no_elon', ['ELON MUSK', 'NO FUNDÓ TESLA'], ['¿TÚ SABÍAS', 'QUE NO LA FUNDÓ?', '⚡'],
  "Elon Musk… no fundó Tesla. "
  "Mucha gente cree que Tesla fue idea de Elon, pero no. "
  "En 2003, dos ingenieros de California, Martin Eberhard y Marc Tarpenning, fundaron la empresa. "
  "Su idea era hacer un carro eléctrico que no fuera aburrido, sino rápido y bonito. "
  "Le pusieron Tesla en honor a Nikola Tesla, el inventor que trabajó con la corriente eléctrica. "
  "Pero necesitaban dinero, mucho dinero. "
  "En 2004 llegó Elon Musk, que ya era millonario por PayPal, y metió millones. Se volvió el mayor inversionista y presidente de la junta. "
  "Con los años, Elon se fue quedando con el control. "
  "En 2007, Eberhard salió de la empresa, y después hubo hasta una demanda por quién podía llamarse fundador. "
  "Al final llegaron a un acuerdo: ahora cinco personas, incluido Elon, pueden llamarse fundadores de Tesla. "
  "Y otro dato: el primer carro de Tesla, el Roadster, salió en 2008 y usaba miles de baterías parecidas a las de las computadoras portátiles. Muchos se burlaron, y hoy Tesla es de las marcas de carros más valiosas del mundo. ¿Tú sabías que Elon no la empezó? Si te gustó, compártelo con alguien que maneje, y sígueme, porque todos los días subo una historia real así, de carros y de la calle.",
  [dict(en='Elon Musk…', fondo='ciudad', veh=[('modcar', 540, 1720, 1.3, C)]),
   dict(en='Mucha gente', fondo='ciudad', per=[(250, None, VE, 'happy', True), (800, 'lady', MO, 'happy', True)], cards=[('❌', 'NO FUE SU IDEA', 'no.')]),
   dict(en='En 2003,', fondo='oficina', per=[(300, 'glasses', AZ, 'happy', True), (760, 'glasses', NE, 'happy', False)], badge=('2003', 'CALIFORNIA', '2003,')),
   dict(en='Su idea', fondo='carretera', veh=[('modcar', 540, 1720, 1.2, C)], cards=[('⚡', 'ELÉCTRICO', 'eléctrico'), ('🚀', 'RÁPIDO', 'rápido')]),
   dict(en='Le pusieron', fondo='taller', per=[(400, 'top', NE, 'normal', False)], badge=('NIKOLA', 'TESLA', 'Nikola'), cards=[('⚡', None, 'corriente')]),
   dict(en='Pero necesitaban', fondo='oficina', per=[(540, 'glasses', AZ, 'sad', True)], cards=[('💸', 'SIN DINERO', 'dinero,')]),
   dict(en='En 2004', fondo='oficina', per=[(300, None, NE, 'happy', True)], badge=('2004', 'LLEGA ELON', 'Elon'), cards=[('💰', 'MILLONES', 'millones.')]),
   dict(en='Con los años,', fondo='oficina', per=[(540, None, NE, 'happy', True)], cards=[('👑', 'EL CONTROL', 'control.')]),
   dict(en='En 2007,', fondo='juzgado', per=[(200, 'glasses', AZ, 'shock', True)], cards=[('🚪', 'SALIÓ', 'salió'), ('⚖️', 'DEMANDA', 'demanda')]),
   dict(en='Al final', fondo='oficina', per=[(150, 'glasses', AZ, 'happy', False, 0.75), (330, 'glasses', NE, 'happy', False, 0.75), (540, None, NE, 'happy', False, 0.75), (750, None, VE, 'happy', False, 0.75), (930, None, NA, 'happy', False, 0.75)], badge=('5', 'FUNDADORES', 'cinco'))],
  "Elon Musk NO fundó Tesla ⚡😳 ¿Tú sabías? 👇 Sígueme para más historias así #tesla #elonmusk #carros #historia #animacion",
  "Elon Musk NO fundó Tesla ⚡😳 #shorts")

# 5 Toyota
v('toyota_telares', ['TOYOTA NO EMPEZÓ', 'HACIENDO CARROS'], ['¿TÚ TIENES', 'UN TOYOTA?', '🚗'],
  "Toyota, una de las marcas de carros más grandes del mundo, no empezó haciendo carros… empezó haciendo máquinas para tejer. "
  "En Japón, un joven llamado Sakichi Toyoda veía a su mamá tejer a mano, horas y horas, cansadísima. "
  "Así que se puso a inventar un telar que hiciera el trabajo más fácil. "
  "Con los años creó un telar automático tan bueno que se paraba solo cuando un hilo se rompía, para no echar a perder la tela. "
  "Fue un éxito enorme, y una empresa inglesa le compró los derechos de ese invento. "
  "Ese dinero lo usó su hijo, Kiichiro, para hacer algo que soñaba: fabricar carros japoneses. "
  "Abrió una sección de autos dentro de la empresa de telares, y en 1937 nació Toyota Motor. "
  "Le cambiaron la letra de Toyoda a Toyota porque sonaba mejor y se escribía más fácil en japonés. "
  "Hoy Toyota vende millones de carros cada año… y todo empezó con un hijo que quería ayudar a su mamá. "
  "Y la idea del telar que se para solo, Toyota la sigue usando hasta hoy en sus fábricas: si algo sale mal, se detiene la línea para arreglarlo en ese momento. ¿Tú tienes un Toyota? Si te gustó, compártelo con alguien que maneje, y sígueme, porque todos los días subo una historia real así, de carros y de la calle.",
  [dict(en='Toyota, una', fondo='ciudad', veh=[('modcar', 540, 1720, 1.3, C)], cards=[('🧵', None, 'tejer.')]),
   dict(en='En Japón,', fondo='casa', per=[(300, None, AZ, 'sad', False, 0.8), (720, 'lady', MO, 'sad', False)], badge=('JAPÓN', 'SAKICHI TOYODA', 'Sakichi'), cards=[('🧶', 'TEJÍA A MANO', 'mano,')]),
   dict(en='Así que se puso', fondo='taller', per=[(380, None, AZ, 'happy', True)], cards=[('💡', 'UN TELAR', 'telar')]),
   dict(en='Con los años', fondo='fabrica', per=[(260, None, AZ, 'happy', True)], cards=[('🤖', 'AUTOMÁTICO', 'automático'), ('✋', 'SE PARABA SOLO', 'solo')]),
   dict(en='Fue un éxito', fondo='oficina', per=[(300, None, AZ, 'happy', True), (780, 'top', NE, 'happy', False)], badge=('VENDIÓ', 'LA PATENTE', 'derechos'), cards=[('💰', None, 'compró')]),
   dict(en='Ese dinero', fondo='taller', per=[(380, 'glasses', VE, 'happy', True)], badge=('KIICHIRO', 'SU HIJO', 'Kiichiro,'), cards=[('🚗', 'CARROS JAPONESES', 'japoneses.')]),
   dict(en='Abrió una sección', fondo='fabrica', veh=[('oldcar', 540, 1700, 1.1, NE)], badge=('1937', 'TOYOTA MOTOR', '1937')),
   dict(en='Le cambiaron', fondo='oficina', badge=('TOYODA', '→ TOYOTA', 'letra'), cards=[('✍️', 'SONABA MEJOR', 'mejor')]),
   dict(en='Hoy Toyota', fondo='carretera', veh=[('modcar', 300, 1500, 0.7, C), ('modcar', 760, 1600, 0.7, VE), ('modcar', 480, 1800, 0.7, NE)], cards=[('❤️', 'POR SU MAMÁ', 'mamá.')])],
  "Toyota NO empezó haciendo carros… empezó haciendo máquinas de TEJER 🧵🚗 ¿Tú tienes un Toyota? 👇 #toyota #carros #historia #datoscuriosos #animacion",
  "Toyota empezó haciendo máquinas de TEJER 🧵🚗 #shorts")

# 6 Honda
v('honda_rechazado', ['TOYOTA LO RECHAZÓ', 'Y FUNDÓ HONDA'], ['¿TÚ TE HUBIERAS', 'RENDIDO?', '🏍️'],
  "A este hombre lo rechazó Toyota… y por eso hoy existe Honda. "
  "Soichiro Honda era hijo de un herrero en Japón y desde niño le encantaban los motores. "
  "De joven diseñó anillos de pistón y fue a ofrecérselos a Toyota. "
  "Se los rechazaron: dijeron que no servían para lo que necesitaban. "
  "No se rindió. Estudió, mejoró su diseño, y al final Toyota sí se los compró. "
  "Construyó una fábrica… y durante la guerra un bombardeo la dañó, y luego un terremoto la terminó de destruir. "
  "Le quedó poco. Después de la guerra no había gasolina, y la gente no podía moverse. "
  "Así que Soichiro le puso un pequeño motor a su bicicleta. Los vecinos lo vieron y todos querían una. "
  "Así empezó Honda, en 1948. Primero motos, luego carros, y hoy es una de las marcas más grandes del mundo. "
  "Todo porque no se rindió después de tantos golpes. "
  "Soichiro decía que el éxito es noventa y nueve por ciento fracaso. Y su vida es la prueba de que tenía razón. ¿Tú te hubieras rendido? Si te gustó, compártelo con alguien que maneje, y sígueme, porque todos los días subo una historia real así, de carros y de la calle.",
  [dict(en='A este hombre', fondo='ciudad', veh=[('moto', 540, 1720, 1.3, C)]),
   dict(en='Soichiro Honda', fondo='taller', per=[(380, 'cap', AZ, 'happy', True)], badge=('SOICHIRO', 'HONDA', 'Soichiro'), cards=[('🔨', 'HIJO DE HERRERO', 'herrero')]),
   dict(en='De joven', fondo='oficina', per=[(300, 'cap', AZ, 'happy', True), (780, 'top', NE, 'normal', False)], cards=[('⚙️', 'PISTONES', 'pistón')]),
   dict(en='Se los rechazaron:', fondo='oficina', per=[(300, 'cap', AZ, 'sad', False), (780, 'top', NE, 'normal', True)], cards=[('❌', 'RECHAZADO', 'rechazaron:')]),
   dict(en='No se rindió.', fondo='taller', per=[(400, 'cap', AZ, 'happy', True)], cards=[('📚', 'ESTUDIÓ', 'Estudió,'), ('✅', 'SE LOS COMPRARON', 'compró.')]),
   dict(en='Construyó una', fondo='fabrica', boom='bombardeo', cards=[('💥', 'BOMBARDEO', 'bombardeo'), ('🌋', 'TERREMOTO', 'terremoto')]),
   dict(en='Le quedó poco.', fondo='noche', per=[(540, 'cap', AZ, 'sad', False)], cards=[('⛽', 'SIN GASOLINA', 'gasolina,')]),
   dict(en='Así que Soichiro', fondo='ciudad', veh=[('moto', 540, 1700, 1.2, C)], per=[(180, None, VE, 'happy', False, 0.8), (900, 'lady', MO, 'happy', False, 0.8)], cards=[('🚲', 'BICI CON MOTOR', 'bicicleta.')]),
   dict(en='Así empezó', fondo='carretera', veh=[('moto', 300, 1600, 0.8, C), ('modcar', 700, 1750, 0.8, '#e9ecef')], badge=('1948', 'HONDA', '1948.')),
   dict(en='Todo porque', fondo='ciudad', per=[(540, 'cap', AZ, 'happy', True)], cards=[('💪', 'NUNCA SE RINDIÓ', 'rindió')])],
  "A este hombre lo RECHAZÓ Toyota… y por eso existe Honda 🏍️💪 ¿Tú te hubieras rendido? 👇 #honda #toyota #carros #historia #animacion",
  "Toyota lo RECHAZÓ… y fundó Honda 🏍️💪 #shorts")

# 7 Ferrari caballito
v('ferrari_caballito', ['EL CABALLITO DE FERRARI', 'ERA DE UN PILOTO DE GUERRA'], ['¿TÚ SABÍAS', 'DE DÓNDE VENÍA?', '🐎'],
  "El caballito negro de Ferrari… era de un piloto de guerra. "
  "En la Primera Guerra Mundial, el piloto más famoso de Italia era Francesco Baracca. "
  "Derribó decenas de aviones enemigos y pintaba en su avión un caballo negro parado en dos patas. "
  "Baracca murió en combate en 1918, y se volvió un héroe nacional. "
  "Años después, en 1923, un joven piloto de carreras llamado Enzo Ferrari ganó una carrera en Italia. "
  "Entre el público estaban los papás de Baracca. "
  "La mamá se acercó a Enzo y le dijo: ponle el caballo de mi hijo a tus carros, te va a dar buena suerte. "
  "Enzo le hizo caso. Le agregó un fondo amarillo, que es el color de su ciudad, Módena. "
  "Y así nació el escudo de Ferrari, uno de los logos más famosos del planeta. "
  "Cada vez que ves un Ferrari, estás viendo el recuerdo de un piloto de guerra. "
  "Y el de Ferrari no es el único caballo famoso: Porsche también tiene uno en su escudo, pero ese viene del escudo de su ciudad, Stuttgart. ¿Tú sabías de dónde venía? Si te gustó, compártelo con alguien que maneje, y sígueme, porque todos los días subo una historia real así, de carros y de la calle.",
  [dict(en='El caballito', fondo='pista', veh=[('race', 540, 1700, 1.2, C)], cards=[('🐎', None, 'guerra.')]),
   dict(en='En la Primera', fondo='cielo', veh=[('avion', 540, 1000, 1.2, '#8d99ae')], badge=('1918', 'ITALIA', 'Italia'), cards=[('✈️', 'FRANCESCO BARACCA', 'Baracca.')]),
   dict(en='Derribó decenas', fondo='cielo', veh=[('avion', 540, 1000, 1.2, '#8d99ae')], boom='enemigos', cards=[('🐎', 'CABALLO NEGRO', 'caballo')]),
   dict(en='Baracca murió', fondo='noche', cards=[('🕊️', 'HÉROE NACIONAL', 'héroe')], badge=('1918', None, '1918,')),
   dict(en='Años después,', fondo='pista', veh=[('race', 540, 1650, 1.1, C)], badge=('1923', 'ENZO FERRARI', '1923,'), cards=[('🏆', 'GANÓ', 'ganó')]),
   dict(en='Entre el público', fondo='pista', per=[(300, 'top', NE, 'happy', False), (520, 'lady', MO, 'happy', False)]),
   dict(en='La mamá se acercó', fondo='pista', per=[(300, 'lady', MO, 'happy', True), (760, 'cap', C, 'happy', False)], bubble=('Ponle el caballo de mi hijo', '🐎', 'suerte.')),
   dict(en='Enzo le hizo', fondo='taller', per=[(320, 'cap', C, 'happy', True)], cards=[('🟨', 'AMARILLO DE MÓDENA', 'amarillo,')]),
   dict(en='Y así nació', fondo='pista', veh=[('race', 540, 1700, 1.2, C)], badge=('ESCUDO', 'FERRARI', 'escudo')),
   dict(en='Cada vez que', fondo='ciudad', veh=[('race', 540, 1700, 1.2, C)], cards=[('✈️', 'RECUERDO DE UN PILOTO', 'recuerdo')])],
  "El caballito de Ferrari era de un PILOTO DE GUERRA ✈️🐎 ¿Tú sabías? 👇 Sígueme para más historias así #ferrari #carros #historia #datoscuriosos #animacion",
  "El caballito de Ferrari era de un PILOTO DE GUERRA ✈️🐎 #shorts")

# 8 Porsche 911
v('porsche_901', ['EL PORSCHE 911', 'SE IBA A LLAMAR 901'], ['¿911 O 901?', '¿CUÁL TE GUSTA MÁS?', '🏎️'],
  "El Porsche 911, uno de los carros más famosos del mundo, no se iba a llamar así. Se iba a llamar 901. "
  "En 1963, Porsche presentó su nuevo deportivo en el salón del automóvil de Frankfurt, con el nombre 901. "
  "Todo iba perfecto… hasta que llegó una carta de Peugeot. "
  "Peugeot, la marca francesa, decía que ellos ya usaban nombres de tres números con un cero en medio, como el 204 o el 404, y que en Francia tenían ese estilo protegido. "
  "Porsche quería vender en Francia, así que no podía pelear. "
  "Tuvieron que cambiar el nombre rapidísimo, y ya habían impreso folletos y piezas con el 901. "
  "La solución fue sencilla: cambiar el cero por otro uno. Y así quedó: 911. "
  "Se dice que hasta usaron las mismas letras de metal que ya tenían, solo cambiando un número. "
  "Hoy el 911 tiene más de sesenta años y sigue siendo el carro estrella de Porsche. "
  "Todo por un cero. "
  "Por cierto, alcanzaron a salir muy poquitos carros con el nombre 901, y hoy valen una fortuna. ¿911 o 901, cuál te gusta más? Si te gustó, compártelo con alguien que maneje, y sígueme, porque todos los días subo una historia real así, de carros y de la calle.",
  [dict(en='El Porsche 911,', fondo='carretera', veh=[('race', 540, 1700, 1.2, '#adb5bd')], cards=[('9️⃣', '901', 'llamar')]),
   dict(en='En 1963,', fondo='salon', veh=[('race', 540, 1600, 1.1, '#adb5bd')], badge=('901', 'FRANKFURT 1963', '1963,')),
   dict(en='Todo iba perfecto…', fondo='oficina', per=[(400, 'glasses', NE, 'shock', False)], cards=[('✉️', 'CARTA DE PEUGEOT', 'Peugeot.')]),
   dict(en='Peugeot, la marca', fondo='oficina', per=[(300, 'top', AZ, 'normal', True)], badge=('X0X', '204 · 404', 'cero'), cards=[('🇫🇷', 'PROTEGIDO', 'protegido.')]),
   dict(en='Porsche quería', fondo='oficina', per=[(540, 'glasses', NE, 'sad', False)], cards=[('🇫🇷', 'QUERÍA VENDER AHÍ', 'Francia,')]),
   dict(en='Tuvieron que', fondo='fabrica', cards=[('⏱️', 'RAPIDÍSIMO', 'rapidísimo,'), ('📄', 'YA IMPRESOS', 'impreso')]),
   dict(en='La solución', fondo='salon', badge=('901 → 911', None, 'uno.'), veh=[('race', 540, 1700, 1.1, '#adb5bd')]),
   dict(en='Se dice que', fondo='taller', cards=[('🔤', 'MISMAS LETRAS', 'letras')]),
   dict(en='Hoy el 911', fondo='carretera', veh=[('race', 540, 1700, 1.2, '#adb5bd')], badge=('+60 AÑOS', None, 'sesenta')),
   dict(en='Todo por un cero.', fondo='salon', badge=('0', 'TODO POR UN CERO', 'cero.'))],
  "El Porsche 911 se iba a llamar 901… y Peugeot no lo dejó 😳🏎️ ¿911 o 901? 👇 #porsche #carros #historia #datoscuriosos #animacion",
  "El Porsche 911 se iba a llamar 901 😳🏎️ #shorts")

# 9 Modelo T negro
v('ford_negro', ['CUALQUIER COLOR', 'SIEMPRE QUE SEA NEGRO'], ['¿DE QUÉ COLOR', 'ES TU CARRO?', '🎨'],
  "Henry Ford decía que podías comprar su carro del color que quisieras… siempre y cuando fuera negro. "
  "A principios de los años mil novecientos, los carros eran un lujo para ricos. "
  "Ford quería que cualquier trabajador pudiera tener uno, y para eso tenía que hacerlos baratísimos. "
  "Su gran idea fue la línea de ensamblaje: el carro avanza sobre una banda, y cada trabajador hace siempre la misma tarea. "
  "Pasaron de tardar unas doce horas en armar un carro a solo como hora y media. "
  "Pero había un problema: la pintura. Tenía que secarse antes de seguir, y eso hacía más lenta la línea. "
  "Se dice que la pintura negra que usaban era la que secaba más rápido, así que durante años, todos los Modelo T salieron negros. "
  "El resultado: el carro bajó tanto de precio que se vendieron más de quince millones. "
  "Cuando otras marcas empezaron a ofrecer colores, Ford tuvo que ceder. "
  "Y lo curioso es que al principio el Modelo T sí se vendía en otros colores, como gris, verde, azul y rojo. El negro solito llegó después, cuando ya los hacían por montones. ¿De qué color es tu carro? Si te gustó, compártelo con alguien que maneje, y sígueme, porque todos los días subo una historia real así, de carros y de la calle.",
  [dict(en='Henry Ford decía', fondo='ciudad', veh=[('oldcar', 300, 1650, 0.8, NE), ('oldcar', 760, 1780, 0.8, NE)], cards=[('🎨', 'SOLO NEGRO', 'negro.')]),
   dict(en='A principios', fondo='ciudad_vieja', per=[(300, 'top', NE, 'happy', False), (760, 'lady', MO, 'happy', False)], cards=[('💎', 'LUJO', 'lujo')]),
   dict(en='Ford quería', fondo='fabrica', per=[(400, 'top', NE, 'happy', True)], badge=('HENRY', 'FORD', 'Ford'), cards=[('👷', 'PARA TRABAJADORES', 'trabajador')]),
   dict(en='Su gran idea', fondo='linea', cards=[('🏭', 'LÍNEA DE ENSAMBLAJE', 'ensamblaje:')]),
   dict(en='Pasaron de', fondo='linea', badge=('12 H → 1.5 H', 'POR CARRO', 'hora')),
   dict(en='Pero había', fondo='linea', cards=[('🖌️', 'LA PINTURA', 'pintura.'), ('⏳', 'TARDABA EN SECAR', 'secarse')]),
   dict(en='Se dice que', fondo='fabrica', veh=[('oldcar', 540, 1700, 1.2, NE)], badge=('NEGRO', 'SECABA MÁS RÁPIDO', 'rápido,')),
   dict(en='El resultado:', fondo='carretera', veh=[('oldcar', 300, 1500, 0.6, NE), ('oldcar', 760, 1600, 0.6, NE), ('oldcar', 480, 1800, 0.6, NE)], badge=('+15 MILLONES', 'VENDIDOS', 'quince')),
   dict(en='Cuando otras', fondo='ciudad', veh=[('oldcar', 300, 1650, 0.8, C), ('oldcar', 760, 1780, 0.8, VE)], cards=[('🌈', 'COLORES', 'colores,')])],
  "Henry Ford: 'del color que quieras… siempre que sea NEGRO' 😂🚗 ¿De qué color es tu carro? 👇 #ford #carros #historia #datoscuriosos #animacion",
  "Ford: cualquier color… siempre que sea NEGRO 😂🚗 #shorts")

# 10 Ford sueldo doble
v('ford_sueldo_doble', ['FORD LE DUPLICÓ', 'EL SUELDO A TODOS'], ['¿TU JEFE HARÍA', 'ALGO ASÍ?', '💵'],
  "En 1914, Henry Ford le duplicó el sueldo a sus trabajadores… y todos dijeron que se había vuelto loco. "
  "En su fábrica, el trabajo en la línea de ensamblaje era tan aburrido y cansado que la gente renunciaba a cada rato. "
  "Ford tenía que estar contratando y entrenando gente nueva todo el tiempo, y eso le salía carísimo. "
  "Así que anunció algo nunca visto: cinco dólares al día, casi el doble de lo que se pagaba, y jornadas más cortas. "
  "Al día siguiente, miles de personas llegaron a la fábrica pidiendo trabajo. Hubo tantos que se armó un desorden en la calle. "
  "Los otros empresarios estaban furiosos: decían que iba a quebrar. "
  "Pero pasó lo contrario. Los trabajadores ya no se iban, trabajaban mejor, y además, con ese sueldo, ellos mismos podían comprar un Ford. "
  "Las ganancias de Ford subieron, y otras empresas tuvieron que subir sueldos también. "
  "Ese día, con el frío de enero, la policía hasta usó mangueras de agua para controlar a la multitud que quería entrar a trabajar. ¿Tu jefe haría algo así? Si te gustó, compártelo con alguien que maneje, y sígueme, porque todos los días subo una historia real así, de carros y de la calle.",
  [dict(en='En 1914,', fondo='fabrica', per=[(400, 'top', NE, 'happy', True)], badge=('1914', 'SUELDO x2', '1914,'), cards=[('🤪', '¿LOCO?', 'loco.')]),
   dict(en='En su fábrica,', fondo='linea', per=[(300, 'cap', AZ, 'sad', False), (760, 'cap', VE, 'sad', False)], cards=[('😩', 'ABURRIDO', 'aburrido'), ('🚪', 'RENUNCIABAN', 'renunciaba')]),
   dict(en='Ford tenía que', fondo='oficina', per=[(400, 'top', NE, 'sad', True)], cards=[('💸', 'CARÍSIMO', 'carísimo.')]),
   dict(en='Así que anunció', fondo='fabrica', per=[(320, 'top', NE, 'happy', True)], badge=('$5', 'AL DÍA', 'dólares'), cards=[('⏰', 'MENOS HORAS', 'cortas.')]),
   dict(en='Al día siguiente,', fondo='ciudad_vieja', per=[(120, 'cap', AZ, 'shock', True, 0.75), (300, 'cap', VE, 'shock', True, 0.75), (480, 'top', NE, 'shock', True, 0.75), (660, 'cap', C, 'shock', True, 0.75), (840, 'cap', NA, 'shock', True, 0.75), (1000, 'cap', MO, 'shock', True, 0.75)], badge=('MILES', 'PIDIENDO TRABAJO', 'miles')),
   dict(en='Los otros empresarios', fondo='oficina', per=[(300, 'top', C, 'shock', True), (760, 'top', NE, 'shock', True)], bubble=('¡Va a quebrar!', '😡', 'quebrar.')),
   dict(en='Pero pasó', fondo='linea', per=[(300, 'cap', AZ, 'happy', False), (760, 'cap', VE, 'happy', False)], cards=[('😊', 'YA NO SE IBAN', 'iban,'), ('🚗', 'SE COMPRABAN UN FORD', 'comprar')]),
   dict(en='Las ganancias', fondo='oficina', badge=('📈', 'GANANCIAS', 'ganancias'), cards=[('💵', 'SUBIERON SUELDOS', 'sueldos')])],
  "En 1914 Henry Ford le DUPLICÓ el sueldo a todos… y le salió bien 💵🚗 ¿Tu jefe haría algo así? 👇 #ford #historia #trabajo #datoscuriosos #animacion",
  "Ford le DUPLICÓ el sueldo a todos 💵🚗 #shorts")

# 11 Ojos de gato
v('ojos_de_gato', ['UN GATO', 'LE SALVÓ LA VIDA'], ['¿A TI TE HAN', 'SALVADO EN LA NOCHE?', '🐈'],
  "Los reflectores que brillan en medio de la carretera de noche… existen gracias a un gato. "
  "Inglaterra, años treinta. Percy Shaw manejaba de noche por una carretera oscura, con niebla, sin luces y con barrancos a los lados. "
  "Cuenta la historia que de repente vio dos luces brillando enfrente: eran los ojos de un gato reflejando sus faros. "
  "Frenó, y se dio cuenta de que iba directo hacia la orilla. El gato le salvó la vida. "
  "Percy pensó: ¿y si ponemos ojos de gato en todas las carreteras? "
  "Inventó una piedrita con dos vidrios que reflejan la luz de los faros, metida en una base de hule. "
  "Y lo más genial: cuando un carro le pasa encima, el hule se hunde y limpia los vidrios solo, con el agua de la lluvia. "
  "En 1934 lo patentó. Durante la Segunda Guerra Mundial, cuando las ciudades apagaban las luces por los bombardeos, se volvieron indispensables. "
  "Percy se hizo millonario, y hoy hay millones en carreteras de todo el mundo. "
  "Lo más curioso es que, aunque se hizo rico, Percy vivió casi toda su vida en la misma casa donde creció. ¿A ti te han salvado en la noche? Si te gustó, compártelo con alguien que maneje, y sígueme, porque todos los días subo una historia real así, de carros y de la calle.",
  [dict(en='Los reflectores', fondo='noche_road', cards=[('🐈', None, 'gato.')]),
   dict(en='Inglaterra, años', fondo='noche_road', veh=[('oldcar', 540, 1700, 1.2, NE)], badge=('INGLATERRA', 'PERCY SHAW', 'Percy'), cards=[('🌫️', 'NIEBLA', 'niebla,')]),
   dict(en='Cuenta la historia', fondo='noche_road', cards=[('👀', 'DOS LUCES', 'luces'), ('🐈', 'UN GATO', 'gato')]),
   dict(en='Frenó,', fondo='noche_road', veh=[('oldcar', 540, 1700, 1.2, NE)], boom='orilla.', badge=('¡LE SALVÓ', 'LA VIDA!', 'vida.')),
   dict(en='Percy pensó:', fondo='taller', per=[(400, 'top', NE, 'happy', True)], bubble=('¿Ojos de gato en todas las carreteras?', '💡', 'carreteras?')),
   dict(en='Inventó una', fondo='taller', cards=[('💎', 'DOS VIDRIOS', 'vidrios'), ('⚫', 'BASE DE HULE', 'hule.')]),
   dict(en='Y lo más genial:', fondo='noche_road', veh=[('modcar', 540, 1700, 1.1, C)], cards=[('🧽', 'SE LIMPIA SOLO', 'limpia'), ('🌧️', None, 'lluvia.')]),
   dict(en='En 1934', fondo='noche', badge=('1934', 'PATENTE', '1934'), cards=[('💡', 'APAGONES DE GUERRA', 'luces')]),
   dict(en='Percy se hizo', fondo='noche_road', badge=('MILLONES', 'EN EL MUNDO', 'mundo.'), cards=[('💰', 'MILLONARIO', 'millonario,')])],
  "Los reflectores de la carretera existen gracias a un GATO 🐈✨ ¿A ti te han salvado de noche? 👇 #carretera #historia #datoscuriosos #manejar #animacion",
  "Los reflectores de la carretera existen gracias a un GATO 🐈✨ #shorts")

# 12 Línea central
v('linea_central', ['LA LÍNEA DE EN MEDIO', 'LA INVENTÓ UNA DOCTORA'], ['¿TÚ RESPETAS', 'LA LÍNEA?', '🛣️'],
  "La línea pintada en medio de la carretera… la inventó una doctora que casi muere atropellada. "
  "California, 1917. La doctora June McCarroll manejaba su Ford Modelo T por una carretera del desierto para atender a sus pacientes. "
  "De repente, un camión venía por en medio del camino, directo hacia ella. "
  "Tuvo que volantearse y salirse a la arena para no chocar. "
  "Ahí pensó algo muy sencillo: si hubiera una línea pintada en medio, cada quien sabría cuál es su lado. "
  "Fue con las autoridades del condado a proponerlo… y la ignoraron. "
  "Pero no se rindió: ella misma pintó una línea blanca a mano en un tramo de la carretera para demostrar que funcionaba. "
  "Luego se juntó con grupos de mujeres de todo el estado, y durante años mandaron cartas y presionaron al gobierno. "
  "En 1924, California aprobó pintar líneas centrales en sus carreteras, y la idea se copió en todo el mundo. "
  "Hoy, un tramo de carretera en California lleva su nombre como homenaje: Doctora June McCarroll. ¿Tú respetas la línea? Si te gustó, compártelo con alguien que maneje, y sígueme, porque todos los días subo una historia real así, de carros y de la calle.",
  [dict(en='La línea pintada', fondo='carretera', veh=[('modcar', 540, 1720, 1.2, VE)], cards=[('👩‍⚕️', 'UNA DOCTORA', 'doctora')]),
   dict(en='California, 1917.', fondo='desierto', veh=[('oldcar', 540, 1700, 1.1, NE)], badge=('1917', 'CALIFORNIA', 'California,'), cards=[('🩺', 'JUNE MCCARROLL', 'McCarroll')]),
   dict(en='De repente,', fondo='desierto', veh=[('truck', 540, 1600, 1.0, '#8d6e63')], cards=[('😱', 'DE FRENTE', 'directo')]),
   dict(en='Tuvo que', fondo='desierto', veh=[('oldcar', 760, 1760, 1.0, NE)], boom='chocar.'),
   dict(en='Ahí pensó', fondo='desierto', per=[(380, 'lady', '#ffffff', 'happy', True)], bubble=('¡Una línea en medio!', '💡', 'lado.')),
   dict(en='Fue con las', fondo='oficina', per=[(300, 'lady', '#ffffff', 'normal', True), (780, 'top', NE, 'normal', False)], cards=[('🙄', 'LA IGNORARON', 'ignoraron.')]),
   dict(en='Pero no se rindió:', fondo='desierto_linea', per=[(380, 'lady', '#ffffff', 'happy', False)], cards=[('🖌️', 'LA PINTÓ ELLA', 'pintó')]),
   dict(en='Luego se juntó', fondo='ciudad_vieja', per=[(150, 'lady', MO, 'happy', True, 0.8), (380, 'lady', C, 'happy', True, 0.8), (620, 'lady', VE, 'happy', True, 0.8), (860, 'lady', NA, 'happy', True, 0.8)], cards=[('✉️', 'CARTAS', 'cartas')]),
   dict(en='En 1924,', fondo='carretera', badge=('1924', 'LEY EN CALIFORNIA', '1924,'), cards=[('🌍', 'TODO EL MUNDO', 'mundo.')])],
  "La línea de en medio de la carretera la inventó una DOCTORA que casi choca 👩‍⚕️🛣️ ¿Tú la respetas? 👇 #carretera #historia #datoscuriosos #manejar #animacion",
  "La línea de la carretera la inventó una DOCTORA 👩‍⚕️🛣️ #shorts")

# 13 Retrovisor
v('espejo_retrovisor', ['EL ESPEJO RETROVISOR', 'NACIÓ EN UNA CARRERA'], ['¿TÚ USAS', 'TUS ESPEJOS?', '🪞'],
  "El espejo retrovisor de tu carro nació en una carrera… porque un piloto no quiso llevar copiloto. "
  "Indianápolis, 1911. Era la primera carrera de las quinientas millas. "
  "En ese tiempo, cada carro de carreras llevaba dos personas: el piloto, y un mecánico que iba volteando hacia atrás para avisarle quién venía. "
  "Pero un piloto, Ray Harroun, decidió correr solo. Así su carro era más ligero. "
  "Los otros pilotos se quejaron: dijeron que era peligroso, porque no iba a ver quién lo quería rebasar. "
  "Ray tenía la solución: puso un espejo arriba de su carro para ver hacia atrás sin voltear. "
  "Se cuenta que el espejo vibraba tanto que casi no se veía nada… pero ganó la carrera. "
  "La idea de un espejo para ver atrás ya existía, pero esa victoria la hizo famosa. "
  "Poco a poco, los carros normales empezaron a traer espejo, hasta volverse obligatorio. "
  "Lo más curioso: Ray Harroun se retiró casi justo después de esa victoria. Ganó la carrera más importante de su vida, sin copiloto y con un espejo que temblaba. ¿Tú usas tus espejos? Si te gustó, compártelo con alguien que maneje, y sígueme, porque todos los días subo una historia real así, de carros y de la calle.",
  [dict(en='El espejo retrovisor', fondo='carretera', veh=[('modcar', 540, 1720, 1.2, C)], cards=[('🪞', None, 'carrera…')]),
   dict(en='Indianápolis, 1911.', fondo='pista', veh=[('race', 540, 1650, 1.1, AM)], badge=('1911', 'INDIANÁPOLIS 500', 'Indianápolis,')),
   dict(en='En ese tiempo,', fondo='pista', per=[(300, 'cap', AZ, 'normal', True), (720, 'cap', C, 'normal', False)], cards=[('👀', 'VEÍA PARA ATRÁS', 'atrás')]),
   dict(en='Pero un piloto,', fondo='pista', per=[(400, 'cap', AM, 'happy', True)], badge=('RAY', 'HARROUN', 'Harroun,'), cards=[('🪶', 'MÁS LIGERO', 'ligero.')]),
   dict(en='Los otros pilotos', fondo='pista', per=[(250, 'cap', AZ, 'shock', True), (820, 'cap', C, 'shock', True)], bubble=('¡Es peligroso!', '😠', 'peligroso,')),
   dict(en='Ray tenía', fondo='taller', veh=[('race', 540, 1650, 1.1, AM)], cards=[('🪞', 'UN ESPEJO', 'espejo')]),
   dict(en='Se cuenta que', fondo='pista', veh=[('race', 540, 1700, 1.2, AM)], badge=('¡GANÓ!', None, 'ganó')),
   dict(en='La idea de', fondo='ciudad_vieja', cards=[('📰', 'SE HIZO FAMOSA', 'famosa.')]),
   dict(en='Poco a poco,', fondo='carretera', veh=[('modcar', 300, 1500, 0.7, C), ('modcar', 760, 1600, 0.7, VE)], badge=('OBLIGATORIO', None, 'obligatorio.'))],
  "El espejo retrovisor nació en una CARRERA 🏁🪞 porque un piloto no quiso copiloto. ¿Tú usas tus espejos? 👇 #carros #historia #datoscuriosos #animacion",
  "El espejo retrovisor nació en una CARRERA 🏁🪞 #shorts")

# 14 Taxi amarillo
v('taxi_amarillo', ['¿POR QUÉ LOS TAXIS', 'SON AMARILLOS?'], ['¿DE QUÉ COLOR SON', 'LOS TAXIS EN TU CIUDAD?', '🚕'],
  "¿Por qué los taxis de Nueva York son amarillos? Por un vendedor de carros que leyó un estudio. "
  "A principios de los años mil novecientos, los taxis eran carísimos. Solo los ricos los usaban. "
  "Un vendedor de carros en Chicago, John Hertz, tenía muchos carros usados que nadie compraba. "
  "Se le ocurrió convertirlos en taxis baratos, para que la gente común también pudiera usarlos. "
  "Pero necesitaba que la gente los viera de lejos, entre todos los demás carros de la calle. "
  "Cuenta la historia que le pidió a una universidad un estudio para saber qué color se ve mejor a la distancia, y la respuesta fue: amarillo. "
  "En 1915 fundó la Yellow Cab Company, la compañía de taxis amarillos, y fue un éxito enorme. "
  "Otras compañías copiaron el color, y años después Nueva York decidió que todos sus taxis oficiales fueran amarillos. "
  "Y por cierto, John Hertz después fundó otra empresa que seguro conoces: la renta de autos Hertz. "
  "Por eso muchas ciudades del mundo copiaron el amarillo para sus taxis: se distingue rapidísimo entre el tráfico. ¿De qué color son los taxis en tu ciudad? Si te gustó, compártelo con alguien que maneje, y sígueme, porque todos los días subo una historia real así, de carros y de la calle.",
  [dict(en='¿Por qué los', fondo='ciudad', veh=[('taxi', 540, 1720, 1.3, '#ffcc00')]),
   dict(en='A principios', fondo='ciudad_vieja', per=[(300, 'top', NE, 'happy', False)], cards=[('💰', 'SOLO RICOS', 'ricos')]),
   dict(en='vendedor de carros en', fondo='ciudad_vieja', per=[(300, 'top', AZ, 'sad', True)], veh=[('oldcar', 760, 1650, 0.7, NE)], badge=('JOHN', 'HERTZ', 'Hertz,')),
   dict(en='Se le ocurrió', fondo='ciudad_vieja', per=[(300, 'top', AZ, 'happy', True)], cards=[('🚕', 'TAXIS BARATOS', 'baratos,')]),
   dict(en='Pero necesitaba', fondo='ciudad', veh=[('oldcar', 300, 1650, 0.7, NE), ('oldcar', 760, 1780, 0.7, '#6c757d')], cards=[('👀', 'QUE SE VIERAN', 'lejos,')]),
   dict(en='Cuenta la historia', fondo='oficina', per=[(320, 'glasses', NE, 'happy', True)], badge=('AMARILLO', 'SE VE MEJOR', 'amarillo.')),
   dict(en='En 1915', fondo='ciudad', veh=[('taxi', 300, 1650, 0.8, '#ffcc00'), ('taxi', 760, 1780, 0.8, '#ffcc00')], badge=('1915', 'YELLOW CAB', '1915')),
   dict(en='Otras compañías', fondo='ciudad', veh=[('taxi', 200, 1500, 0.6, '#ffcc00'), ('taxi', 560, 1620, 0.6, '#ffcc00'), ('taxi', 880, 1780, 0.6, '#ffcc00')], badge=('NUEVA YORK', 'TODOS AMARILLOS', 'Nueva')),
   dict(en='Y por cierto,', fondo='ciudad', per=[(400, 'top', AZ, 'happy', True)], badge=('HERTZ', 'RENTA DE AUTOS', 'Hertz.'))],
  "¿Por qué los taxis son AMARILLOS? 🚕 Todo empezó con un vendedor de carros. ¿De qué color son en tu ciudad? 👇 #taxi #historia #datoscuriosos #animacion",
  "¿Por qué los taxis son AMARILLOS? 🚕 #shorts")

# 15 Tope / Compton
v('tope_premio_nobel', ['EL TOPE LO INVENTÓ', 'UN PREMIO NOBEL'], ['¿TÚ ODIAS', 'LOS TOPES?', '😤'],
  "El tope, ese que odias cuando vas manejando… lo inventó un científico que ganó el premio Nobel. "
  "Arthur Compton fue uno de los físicos más importantes del siglo veinte. "
  "En 1927 ganó el premio Nobel de física por descubrir cómo se comporta la luz cuando choca con los electrones. "
  "Años después se volvió director de una universidad en Estados Unidos, en San Luis. "
  "Y ahí tenía un problema muy diferente: los carros pasaban rapidísimo frente a los salones, y los estudiantes cruzaban la calle. "
  "Compton pensó en una solución sencilla: unos bordos en el camino que obligaran a los carros a bajar la velocidad. "
  "Él les llamaba bordos para controlar el tráfico, y se pusieron alrededor de la universidad en los años cincuenta. "
  "Funcionó: los carros bajaban la velocidad, aunque los choferes se quejaban. "
  "Hoy hay topes en todo el mundo, y en México, en todos lados. "
  "Así que la próxima vez que te des un trancazo en un tope, acuérdate: lo inventó un genio. "
  "En otros países les dicen policías acostados, lomos de burro o reductores de velocidad, pero todos vienen de la misma idea. ¿Tú odias los topes? Si te gustó, compártelo con alguien que maneje, y sígueme, porque todos los días subo una historia real así, de carros y de la calle.",
  [dict(en='El tope,', fondo='carretera_tope', veh=[('modcar', 540, 1720, 1.2, C)], boom='odias'),
   dict(en='Arthur Compton', fondo='taller', per=[(400, 'glasses', NE, 'happy', True)], badge=('ARTHUR', 'COMPTON', 'Arthur')),
   dict(en='En 1927', fondo='salon', per=[(400, 'glasses', NE, 'happy', True)], badge=('1927', 'PREMIO NOBEL', 'Nobel'), cards=[('💡', 'LA LUZ', 'luz')]),
   dict(en='Años después', fondo='universidad', per=[(400, 'glasses', NE, 'happy', True)], cards=[('🎓', 'DIRECTOR', 'director')]),
   dict(en='Y ahí tenía', fondo='universidad', veh=[('modcar', 760, 1650, 0.8, C)], per=[(250, None, VE, 'shock', False, 0.8)], speed=True, cards=[('💨', 'RAPIDÍSIMO', 'rapidísimo')]),
   dict(en='Compton pensó', fondo='universidad', per=[(400, 'glasses', NE, 'happy', True)], bubble=('¡Bordos en el camino!', '💡', 'bordos')),
   dict(en='Él les llamaba', fondo='carretera_tope', badge=('AÑOS 50', 'LOS PRIMEROS TOPES', 'cincuenta.')),
   dict(en='Funcionó:', fondo='carretera_tope', veh=[('modcar', 540, 1720, 1.1, VE)], cards=[('🐢', 'MÁS DESPACIO', 'velocidad,'), ('😤', 'SE QUEJABAN', 'quejaban.')]),
   dict(en='Hoy hay topes', fondo='carretera_tope', badge=('MÉXICO', 'EN TODOS LADOS 😂', 'México,')),
   dict(en='Así que la próxima', fondo='carretera_tope', veh=[('modcar', 540, 1720, 1.2, C)], boom='trancazo', cards=[('🧠', 'LO INVENTÓ UN GENIO', 'genio.')])],
  "El TOPE lo inventó un científico que ganó el PREMIO NOBEL 😂🧠 ¿Tú odias los topes? 👇 #topes #mexico #historia #datoscuriosos #animacion",
  "El TOPE lo inventó un PREMIO NOBEL 😂 #shorts")

# 16 Midgley
v('midgley_gasolina', ['EL INVENTOR MÁS DAÑINO', 'DE LA HISTORIA'], ['¿TÚ SABÍAS', 'ESTA HISTORIA?', '☠️'],
  "Este inventor hizo dos de los inventos que más daño le han hecho al planeta… y uno de sus propios inventos acabó con él. "
  "Thomas Midgley era un químico en Estados Unidos. En los años veinte, los motores cascabeleaban y perdían fuerza. "
  "Midgley encontró la solución: agregarle plomo a la gasolina. Los motores funcionaban mejor y se vendió en todo el mundo. "
  "El problema: el plomo es veneno. Los trabajadores de las fábricas se enfermaban, y el mismo Midgley se intoxicó. "
  "Aun así, dio una conferencia donde se lavó las manos con ese químico para demostrar que era seguro. "
  "Durante décadas, todos respiramos plomo de los escapes de los carros, hasta que se prohibió en casi todo el mundo. "
  "Pero eso no fue todo. Después inventó los gases para refrigeradores que dañaron la capa de ozono. "
  "Al final de su vida, enfermo de polio, inventó un sistema de cuerdas y poleas para levantarse de la cama. "
  "Y en 1944, se enredó en ese mismo aparato… y murió. "
  "Un historiador llegó a decir que este hombre tuvo más impacto en la atmósfera que cualquier otro ser vivo en la historia. ¿Tú sabías esta historia? Si te gustó, compártelo con alguien que maneje, y sígueme, porque todos los días subo una historia real así, de carros y de la calle.",
  [dict(en='Este inventor', fondo='fabrica', cards=[('☠️', None, 'daño')]),
   dict(en='Thomas Midgley', fondo='lab', per=[(400, 'glasses', '#ffffff', 'happy', True)], badge=('THOMAS', 'MIDGLEY', 'Midgley'), veh=[('oldcar', 760, 1700, 0.7, NE)], boom='cascabeleaban'),
   dict(en='Midgley encontró', fondo='lab', per=[(400, 'glasses', '#ffffff', 'happy', True)], cards=[('⛽', 'GASOLINA CON PLOMO', 'plomo')]),
   dict(en='El problema:', fondo='fabrica', per=[(300, 'cap', AZ, 'sad', False), (760, 'cap', VE, 'sad', False)], badge=('☠️', 'EL PLOMO ES VENENO', 'veneno.')),
   dict(en='Aun así,', fondo='salon', per=[(400, 'glasses', '#ffffff', 'happy', True)], cards=[('🙌', 'SE LAVÓ LAS MANOS', 'manos')]),
   dict(en='Durante décadas,', fondo='ciudad', veh=[('oldcar', 300, 1650, 0.8, NE), ('modcar', 760, 1780, 0.8, C)], smoke=True, cards=[('🚫', 'PROHIBIDO', 'prohibió')]),
   dict(en='Pero eso no', fondo='lab', cards=[('🧊', 'REFRIGERADORES', 'refrigeradores'), ('🌍', 'CAPA DE OZONO', 'ozono.')]),
   dict(en='Al final de', fondo='casa', per=[(540, 'glasses', '#ffffff', 'sad', False)], cards=[('🪢', 'CUERDAS Y POLEAS', 'poleas')]),
   dict(en='Y en 1944,', fondo='noche', cards=[('🕊️', 'SU PROPIO INVENTO', 'murió.')], badge=('1944', None, '1944,'))],
  "El inventor más DAÑINO de la historia… y su propio invento acabó con él ☠️ ¿Sabías esta historia? 👇 #historia #inventos #datoscuriosos #animacion",
  "El inventor más DAÑINO de la historia ☠️ #shorts")

# 17 Gladys West
v('gladys_west_gps', ['EL GPS DE TU CELULAR', 'LO HIZO POSIBLE ELLA'], ['¿TÚ SABÍAS', 'QUIÉN ERA?', '📍'],
  "Cada vez que usas el GPS para llegar a algún lado, le debes algo a una mujer que casi nadie conoce. "
  "Gladys West nació en Estados Unidos en 1930, en una familia de campesinos. Desde niña trabajaba en el campo. "
  "Ella sabía que la única forma de salir de ahí era estudiar. Se ganó una beca y estudió matemáticas. "
  "En 1956 entró a trabajar a una base de la Marina, donde fue una de las pocas mujeres afroamericanas. "
  "Su trabajo: hacer cálculos dificilísimos sobre la forma exacta de la Tierra, usando datos de satélites. "
  "Porque la Tierra no es una bola perfecta, y para saber dónde estás con precisión, necesitas conocer su forma real. "
  "Sus modelos matemáticos fueron una de las bases para que el GPS pudiera funcionar. "
  "Durante décadas nadie supo de ella. Su trabajo era casi secreto. "
  "Hasta 2018, ya de ochenta y siete años, fue reconocida en el salón de la fama de la Fuerza Aérea de Estados Unidos. "
  "Y lo más chistoso: ella contó que prefiere usar un mapa de papel en lugar del GPS. ¿Tú sabías quién era? Si te gustó, compártelo con alguien que maneje, y sígueme, porque todos los días subo una historia real así, de carros y de la calle.",
  [dict(en='Cada vez que', fondo='ciudad', veh=[('modcar', 540, 1720, 1.2, VE)], cards=[('📍', 'GPS', 'GPS')]),
   dict(en='Gladys West', fondo='campo', per=[(400, 'girl', MO, 'sad', False, 0.8)], badge=('1930', 'GLADYS WEST', 'Gladys'), cards=[('🌾', 'EN EL CAMPO', 'campo.')]),
   dict(en='Ella sabía', fondo='universidad', per=[(400, 'lady', MO, 'happy', True)], cards=[('📚', 'BECA', 'beca'), ('➗', 'MATEMÁTICAS', 'matemáticas.')]),
   dict(en='En 1956', fondo='oficina', per=[(400, 'lady', MO, 'happy', True)], badge=('1956', 'BASE DE LA MARINA', '1956')),
   dict(en='Su trabajo:', fondo='espacio', cards=[('🛰️', 'SATÉLITES', 'satélites.'), ('🌍', 'FORMA DE LA TIERRA', 'Tierra,')]),
   dict(en='Porque la Tierra', fondo='espacio', cards=[('🥔', 'NO ES UNA BOLA PERFECTA', 'perfecta,')]),
   dict(en='Sus modelos', fondo='espacio', badge=('BASE', 'DEL GPS', 'GPS'), cards=[('🧮', None, 'matemáticos')]),
   dict(en='Durante décadas', fondo='oficina', per=[(540, 'lady', MO, 'normal', False)], cards=[('🤫', 'CASI SECRETO', 'secreto.')]),
   dict(en='Hasta 2018,', fondo='salon', per=[(540, 'lady', MO, 'happy', True)], badge=('2018', 'SALÓN DE LA FAMA', '2018,'))],
  "El GPS de tu celular no existiría sin ELLA 📍👩🏾 ¿Tú sabías quién era? 👇 #gps #historia #datoscuriosos #mujeres #animacion",
  "El GPS no existiría sin ELLA 📍 #shorts")

# 18 Carro eléctrico viejo
v('electrico_antes', ['LOS CARROS ELÉCTRICOS', 'SON MÁS VIEJOS'], ['¿TÚ TENDRÍAS', 'UN ELÉCTRICO?', '⚡'],
  "Los carros eléctricos no son algo nuevo… existían antes que los de gasolina se hicieran populares. "
  "Desde mediados del siglo diecinueve ya había inventores haciendo carritos que funcionaban con baterías. "
  "Y para el año 1900, en Estados Unidos, alrededor de un tercio de los carros eran eléctricos. "
  "La gente los prefería: no hacían ruido, no olían a gasolina, y no tenías que darle vueltas a una manivela para arrancarlos, que a veces te rompía el brazo. "
  "Eran tan populares en la ciudad que hasta la esposa de Henry Ford tenía uno. "
  "Y un dato más: el primer carro en pasar los cien kilómetros por hora, en 1899, fue un carro eléctrico con forma de bala, llamado La Jamais Contente. ¿Entonces qué pasó? Tres cosas. Encontraron mucho petróleo en Texas, y la gasolina se volvió baratísima. "
  "Inventaron el arranque eléctrico para los carros de gasolina, y se acabó lo de la manivela. "
  "Y Ford sacó el Modelo T, mucho más barato que un eléctrico. "
  "Los eléctricos casi desaparecieron… hasta que cien años después regresaron. "
  "¿Tú tendrías un eléctrico? Si te gustó, compártelo con alguien que maneje, y sígueme, porque todos los días subo una historia real así, de carros y de la calle.",
  [dict(en='Los carros eléctricos', fondo='ciudad', veh=[('modcar', 540, 1720, 1.2, VE)], cards=[('⚡', None, 'nuevo…')]),
   dict(en='Desde mediados', fondo='taller', veh=[('benz', 540, 1700, 1.0, NE)], cards=[('🔋', 'BATERÍAS', 'baterías.')]),
   dict(en='Y para el año', fondo='ciudad_vieja', veh=[('oldcar', 300, 1650, 0.7, VE), ('oldcar', 760, 1780, 0.7, NE)], badge=('1900', '1 DE CADA 3', 'tercio')),
   dict(en='La gente los', fondo='ciudad_vieja', per=[(300, 'lady', MO, 'happy', False)], cards=[('🤫', 'SIN RUIDO', 'ruido,'), ('💪', 'MANIVELA', 'manivela')]),
   dict(en='Eran tan populares', fondo='ciudad_vieja', per=[(300, 'lady', C, 'happy', True)], veh=[('oldcar', 760, 1700, 0.8, VE)], cards=[('⚡', 'LA ESPOSA DE FORD', 'esposa')]),
   dict(en='¿Entonces qué pasó?', fondo='desierto', badge=('1', 'PETRÓLEO EN TEXAS', 'Texas,'), cards=[('⛽', 'BARATÍSIMA', 'baratísima.')]),
   dict(en='Inventaron el arranque', fondo='taller', badge=('2', 'ARRANQUE ELÉCTRICO', 'arranque')),
   dict(en='Y Ford sacó', fondo='linea', badge=('3', 'MODELO T BARATO', 'Modelo')),
   dict(en='Los eléctricos casi', fondo='ciudad', veh=[('modcar', 540, 1720, 1.2, VE)], badge=('100 AÑOS', 'DESPUÉS', 'regresaron.'))],
  "Los carros ELÉCTRICOS son más viejos que los de gasolina ⚡🚗 ¿Tú tendrías uno? 👇 #carroselectricos #historia #datoscuriosos #animacion",
  "Los carros ELÉCTRICOS son más viejos que los de gasolina ⚡ #shorts")

# 19 Primera licencia
v('primera_licencia', ['LA PRIMERA LICENCIA', 'DE MANEJO DEL MUNDO'], ['¿TÚ YA TIENES', 'LICENCIA?', '🪪'],
  "La primera licencia de manejo del mundo… se la dieron al inventor del carro, porque sus vecinos ya no lo aguantaban. "
  "Alemania, 1888. Karl Benz ya había inventado su automóvil y lo probaba en las calles de Mannheim. "
  "Pero el carro hacía muchísimo ruido, echaba humo, y olía horrible. "
  "Los vecinos se quejaban, los caballos se espantaban, y la gente le tenía miedo a esa máquina. "
  "Así que Karl Benz le pidió permiso a las autoridades para poder manejarlo sin problemas. "
  "El primero de agosto de 1888 le dieron un permiso por escrito: la primera licencia de manejo de la historia. "
  "Y lo chistoso: él ya tenía licencia… pero su esposa no. "
  "Pocos días después, su esposa Bertha agarró el carro y manejó más de cien kilómetros… sin licencia. "
  "Hoy, en casi todo el mundo necesitas licencia para manejar, y todo empezó con un inventor y unos vecinos enojados. "
  "Por eso a Karl Benz se le considera el primer conductor con licencia de la historia. Y su esposa, la primera que manejó lejos… sin una. ¿Tú ya tienes licencia? Si te gustó, compártelo con alguien que maneje, y sígueme, porque todos los días subo una historia real así, de carros y de la calle.",
  [dict(en='La primera licencia', fondo='ciudad_vieja', veh=[('benz', 540, 1700, 1.3, NE)], cards=[('🪪', None, 'licencia')]),
   dict(en='Alemania, 1888.', fondo='ciudad_vieja', veh=[('benz', 540, 1700, 1.1, NE)], badge=('1888', 'KARL BENZ', 'Karl')),
   dict(en='Pero el carro', fondo='ciudad_vieja', veh=[('benz', 540, 1700, 1.1, NE)], smoke=True, cards=[('🔊', 'RUIDO', 'ruido,'), ('🤢', 'OLÍA HORRIBLE', 'horrible.')]),
   dict(en='Los vecinos se', fondo='ciudad_vieja', per=[(200, 'lady', MO, 'shock', True), (420, 'top', NE, 'shock', True)], veh=[('carriage', 800, 1650, 0.6, C)], bubble=('¡Esa máquina del diablo!', '😡', 'miedo')),
   dict(en='Así que Karl', fondo='oficina', per=[(300, 'top', NE, 'happy', True), (780, 'glasses', AZ, 'normal', False)], cards=[('📝', 'PIDIÓ PERMISO', 'permiso')]),
   dict(en='El primero de', fondo='oficina', badge=('1 AGOSTO 1888', '1ª LICENCIA', 'escrito:'), cards=[('🪪', None, 'licencia', 2)]),
   dict(en='Y lo chistoso:', fondo='ciudad_vieja', per=[(300, 'top', NE, 'happy', False), (760, 'lady', '#8e44ad', 'happy', False)], cards=[('🪪', 'ÉL SÍ', 'licencia…'), ('🚫', 'ELLA NO', 'no.')]),
   dict(en='Pocos días', fondo='carretera_vieja', veh=[('benz', 540, 1700, 1.2, NE)], per=[], cards=[('👩', 'BERTHA', 'Bertha'), ('🚫', 'SIN LICENCIA', 'sin')]),
   dict(en='Hoy, en casi', fondo='ciudad', veh=[('modcar', 540, 1720, 1.2, C)], cards=[('🪪', 'EN TODO EL MUNDO', 'mundo')])],
  "La PRIMERA licencia de manejo del mundo… porque los vecinos ya no aguantaban 😂🪪 ¿Tú ya tienes? 👇 #licencia #carros #historia #animacion",
  "La PRIMERA licencia de manejo del mundo 🪪😂 #shorts")

# 20 Ford fracasó
v('ford_fracaso', ['HENRY FORD FRACASÓ', 'DOS VECES'], ['¿TÚ TE HUBIERAS', 'RENDIDO?', '💪'],
  "Henry Ford fracasó dos veces antes de triunfar… y de uno de sus fracasos nació Cadillac. "
  "En 1899, Ford convenció a unos inversionistas y abrió su primera empresa de carros en Detroit. "
  "Pero hacía muy pocos carros, eran caros, y no se vendían. En menos de dos años la empresa cerró. "
  "Ford no se rindió. En 1901 ganó una carrera de autos, se hizo famoso, y con eso consiguió socios para una segunda empresa. "
  "Pero Ford solo quería hacer carros de carreras, y los socios querían vender carros. Se pelearon, y Ford se fue. "
  "Los socios llamaron a un ingeniero para seguir con la fábrica, y le cambiaron el nombre por el de un francés que fundó Detroit: Cadillac. "
  "Sí, Cadillac nació de la empresa que abandonó Henry Ford. "
  "Y Ford, en 1903, lo intentó por tercera vez: fundó Ford Motor Company, sacó el Modelo T, y cambió el mundo. "
  "Ford decía que el fracaso es solo la oportunidad de empezar de nuevo, pero ahora con más inteligencia. ¿Tú te hubieras rendido? Si te gustó, compártelo con alguien que maneje, y sígueme, porque todos los días subo una historia real así, de carros y de la calle.",
  [dict(en='Henry Ford fracasó', fondo='ciudad_vieja', per=[(540, 'top', NE, 'sad', False)], cards=[('❌', None, 'fracasó'), ('❌', None, 'veces')]),
   dict(en='En 1899,', fondo='fabrica', per=[(300, 'top', NE, 'happy', True)], badge=('1899', 'EMPRESA 1', '1899,')),
   dict(en='Pero hacía', fondo='fabrica', veh=[('oldcar', 540, 1700, 1.0, NE)], badge=('CERRÓ', None, 'cerró.'), boom='cerró.'),
   dict(en='Ford no se', fondo='pista', veh=[('race', 540, 1650, 1.1, NE)], badge=('1901', '¡GANÓ!', 'ganó'), cards=[('🤝', 'SOCIOS', 'socios')]),
   dict(en='Pero Ford solo', fondo='oficina', per=[(300, 'top', NE, 'shock', True), (760, 'top', C, 'shock', True)], cards=[('🏁', 'CARRERAS', 'carreras,'), ('💵', 'VENDER', 'vender')]),
   dict(en='Los socios llamaron', fondo='fabrica', per=[(400, 'glasses', AZ, 'happy', True)], badge=('CADILLAC', None, 'Cadillac.')),
   dict(en='Sí, Cadillac', fondo='ciudad', veh=[('modcar', 540, 1720, 1.2, NE)], cards=[('😳', 'DE SU FRACASO', 'abandonó')]),
   dict(en='Y Ford, en 1903,', fondo='linea', badge=('1903', 'FORD MOTOR COMPANY', '1903,'), cards=[('🌍', 'CAMBIÓ EL MUNDO', 'mundo.')])],
  "Henry Ford FRACASÓ dos veces… y de un fracaso nació CADILLAC 😳 ¿Tú te hubieras rendido? 👇 #ford #cadillac #historia #animacion",
  "Henry Ford FRACASÓ dos veces… y nació CADILLAC 😳 #shorts")

# 21 Audi
v('audi_escucha', ['AUDI SIGNIFICA', '“ESCUCHA”'], ['¿TÚ SABÍAS', 'QUÉ SIGNIFICABA?', '👂'],
  "Audi significa escucha… y nació porque a un hombre le quitaron su propio apellido. "
  "Alemania, 1899. Un ingeniero llamado August Horch fundó su empresa de carros, y le puso su apellido: Horch. "
  "Le fue muy bien, sus carros eran de lujo. "
  "Pero se peleó con los socios de su propia empresa, y en 1909 lo sacaron. "
  "Lo peor: la marca Horch ya era de la empresa, así que no podía usar su propio apellido para hacer carros nuevos. "
  "Abrió otra fábrica y no sabía qué nombre ponerle. "
  "Cuenta la historia que en una reunión, el hijo de uno de sus socios, que estudiaba latín, le dijo: en alemán, horch significa escucha… y en latín, escucha se dice audi. "
  "Y así nació Audi: es su mismo apellido, pero en latín. "
  "Años después, Audi y Horch se juntaron con otras dos marcas, y por eso el logo de Audi tiene cuatro aros. "
  "Así que cada vez que ves un Audi, estás viendo el apellido de August Horch… escondido en latín. ¿Tú sabías qué significaba? Si te gustó, compártelo con alguien que maneje, y sígueme, porque todos los días subo una historia real así, de carros y de la calle.",
  [dict(en='Audi significa', fondo='carretera', veh=[('modcar', 540, 1720, 1.2, '#adb5bd')], cards=[('👂', None, 'escucha…')]),
   dict(en='Alemania, 1899.', fondo='fabrica', per=[(320, 'top', NE, 'happy', True)], badge=('1899', 'AUGUST HORCH', 'Horch')),
   dict(en='Le fue muy', fondo='ciudad_vieja', veh=[('oldcar', 540, 1700, 1.1, AZ)], cards=[('💎', 'DE LUJO', 'lujo.')]),
   dict(en='Pero se peleó', fondo='oficina', per=[(300, 'top', NE, 'shock', True), (760, 'top', C, 'shock', True)], badge=('1909', 'LO SACARON', 'sacaron.')),
   dict(en='Lo peor:', fondo='oficina', per=[(540, 'top', NE, 'sad', False)], cards=[('🚫', 'SIN SU APELLIDO', 'apellido')]),
   dict(en='Abrió otra', fondo='fabrica', per=[(400, 'top', NE, 'normal', False)], cards=[('❓', '¿QUÉ NOMBRE?', 'nombre')]),
   dict(en='Cuenta la historia', fondo='casa', per=[(300, 'top', NE, 'happy', False), (740, None, VE, 'happy', True, 0.8)], bubble=('Horch = escucha = AUDI', '💡', 'audi.')),
   dict(en='Y así nació', fondo='carretera', veh=[('modcar', 540, 1720, 1.2, '#adb5bd')], badge=('HORCH', '= AUDI EN LATÍN', 'latín.')),
   dict(en='Años después,', fondo='ciudad', badge=('4 MARCAS', '= 4 AROS', 'cuatro'), cards=[('⭕', None, 'aros.')])],
  "AUDI significa 'escucha'… y nació porque a su fundador le QUITARON su apellido 👂😳 ¿Sabías? 👇 #audi #carros #historia #datoscuriosos #animacion",
  "AUDI significa ESCUCHA 👂😳 #shorts")
