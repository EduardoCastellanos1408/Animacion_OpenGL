import pygame
import math
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
from PIL import Image

def configurar_luz():
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_COLOR_MATERIAL)
    luz_posicion = [3.0, 5.0, 3.0, 1.0]
    glLightfv(GL_LIGHT0, GL_POSITION, luz_posicion)
    glEnable(GL_FOG)
    glFogi(GL_FOG_MODE, GL_LINEAR)
    glFogfv(GL_FOG_COLOR, [0.0, 0.0, 0.05, 1.0])
    glFogf(GL_FOG_START, 20.0)
    glFogf(GL_FOG_END, 40.0)

def bezier(t, p0, p1, p2, p3):
    t=max(0,min(1,t))
    return (1-t)**3 * p0 + \
           3*(1-t)**2 *t * p1 + \
           3*(1-t) * t**2 * p2 + \
           t**3 * p3

def dibujar_caja(ancho,alto,profundidad):
    a=ancho/ 2
    h=alto/2
    p= profundidad/2

    glBegin(GL_QUADS)

    glNormal3f(0,0,1)
    glVertex3f(-a, -h, p)
    glVertex3f(a, -h, p)
    glVertex3f(a, h, p)
    glVertex3f(-a, h, p)

    glNormal3f(0,0, -1)
    glVertex3f(-a,-h,-p)
    glVertex3f(-a,h,-p)
    glVertex3f(a,h,-p)
    glVertex3f(a,-h,-p)

    glNormal3f(0, 1, 0)
    glVertex3f(-a,h,-p)
    glVertex3f(-a,h,p)
    glVertex3f(a,h,p)
    glVertex3f(a,h,-p)

    glNormal3f(0, -1, 0)
    glVertex3f(-a, -h, -p)
    glVertex3f(a,-h,-p)
    glVertex3f(a, -h, p)
    glVertex3f(-a, -h, p)

    glNormal3f(1,0,0)
    glVertex3f(a, -h, -p)
    glVertex3f(a,h,-p)
    glVertex3f(a,h,p)
    glVertex3f(a, -h, p)

    glNormal3f(-1,0,0)
    glVertex3f(-a,-h,-p)
    glVertex3f(-a, -h, p)
    glVertex3f(-a, h, p)
    glVertex3f(-a, h, -p)

    glEnd()

def cargar_textura(archivo):
    img = Image.open(archivo).convert("RGBA")
    datos = img.tobytes("raw", "RGBA",0,-1)
    ancho,alto = img.size

    textura_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, textura_id)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, ancho, alto, 0, GL_RGBA, GL_UNSIGNED_BYTE, datos)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)
    return textura_id

def dibujar_caja_textura(ancho, alto, profundidad):
    a = ancho / 2
    h = alto / 2
    p = profundidad / 2

    glEnable(GL_TEXTURE_2D)
    glBegin(GL_QUADS)

    # Frente
    glNormal3f(0, 0, 1)
    glTexCoord2f(0, 0); glVertex3f(-a, -h, p)
    glTexCoord2f(1, 0); glVertex3f( a, -h, p)
    glTexCoord2f(1, 1); glVertex3f( a,  h, p)
    glTexCoord2f(0, 1); glVertex3f(-a,  h, p)

    # Atrás
    glNormal3f(0, 0, -1)
    glTexCoord2f(0, 0); glVertex3f( a, -h, -p)
    glTexCoord2f(1, 0); glVertex3f(-a, -h, -p)
    glTexCoord2f(1, 1); glVertex3f(-a,  h, -p)
    glTexCoord2f(0, 1); glVertex3f( a,  h, -p)

    # Arriba
    glNormal3f(0, 1, 0)
    glTexCoord2f(0, 0); glVertex3f(-a, h, -p)
    glTexCoord2f(1, 0); glVertex3f(-a, h,  p)
    glTexCoord2f(1, 1); glVertex3f( a, h,  p)
    glTexCoord2f(0, 1); glVertex3f( a, h, -p)

    # Abajo
    glNormal3f(0, -1, 0)
    glTexCoord2f(0, 0); glVertex3f(-a, -h, -p)
    glTexCoord2f(1, 0); glVertex3f( a, -h, -p)
    glTexCoord2f(1, 1); glVertex3f( a, -h,  p)
    glTexCoord2f(0, 1); glVertex3f(-a, -h,  p)

    # Derecha
    glNormal3f(1, 0, 0)
    glTexCoord2f(0, 0); glVertex3f(a, -h, -p)
    glTexCoord2f(1, 0); glVertex3f(a, -h,  p)
    glTexCoord2f(1, 1); glVertex3f(a,  h,  p)
    glTexCoord2f(0, 1); glVertex3f(a,  h, -p)

    # Izquierda
    glNormal3f(-1, 0, 0)
    glTexCoord2f(0, 0); glVertex3f(-a, -h,  p)
    glTexCoord2f(1, 0); glVertex3f(-a, -h, -p)
    glTexCoord2f(1, 1); glVertex3f(-a,  h, -p)
    glTexCoord2f(0, 1); glVertex3f(-a,  h,  p)

    glEnd()
    glDisable(GL_TEXTURE_2D)

def dibujar_cuerpo(tiempo, textura_cuerpo, rugido, rugido_fase, rugido_timer):
    a = 1.8 / 2
    h = 2.2 / 2
    p = 1.2 / 2

    glPushMatrix()
    if rugido and rugido_fase==2:
        t = rugido_timer/0.3
        inclinacion= bezier(t,0,60,20,25)
        glRotatef(inclinacion,1,0,0)
    elif rugido and rugido_fase == 3:
        glRotatef(25,1,0,0)
    elif rugido and rugido_fase==4:
        glRotatef(25,1,0,0)


    glColor3f(1.0, 1.0, 1.0)
    glScalef(1.0, 1.0 + math.sin(tiempo) * 0.02, 1.0)
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, textura_cuerpo)
    glBegin(GL_QUADS)

    # Frente (panza)
    glNormal3f(0, 0, 1)
    glTexCoord2f(0.1875, 1); glVertex3f(-a, -h, p)
    glTexCoord2f(0.3125, 1); glVertex3f(a, -h, p)
    glTexCoord2f(0.3125, 0); glVertex3f(a, h, p)
    glTexCoord2f(0.1875, 0); glVertex3f(-a, h, p)

    # Atras (espalda)
    glNormal3f(0, 0, -1)
    glTexCoord2f(0.5, 1); glVertex3f(a, -h, -p)
    glTexCoord2f(1.0, 1); glVertex3f(-a, -h, -p)
    glTexCoord2f(1.0, 0); glVertex3f(-a, h, -p)
    glTexCoord2f(0.5, 0); glVertex3f(a, h, -p)

    # Lado derecho
    glNormal3f(1, 0, 0)
    glTexCoord2f(0.3125, 1); glVertex3f(a, -h, -p)
    glTexCoord2f(0.5, 1); glVertex3f(a, -h, p)
    glTexCoord2f(0.5, 0); glVertex3f(a, h, p)
    glTexCoord2f(0.3125, 0); glVertex3f(a, h, -p)

    # Lado izquierdo
    glNormal3f(-1, 0, 0)
    glTexCoord2f(0.0, 1); glVertex3f(-a, -h, p)
    glTexCoord2f(0.1875, 1); glVertex3f(-a, -h, -p)
    glTexCoord2f(0.1875, 0); glVertex3f(-a, h, -p)
    glTexCoord2f(0.0, 0); glVertex3f(-a, h, p)

    glEnd()
    glDisable(GL_TEXTURE_2D)
    glPopMatrix()

def dibujar_boca():
    glPushMatrix()
    glTranslatef(0.0, -0.1, 0.56)
    glColor3f(0.05, 0.05, 0.05)
    dibujar_caja(0.8, 0.15, 0.05)
    glTranslatef(0.0, -0.2, 0.0)
    dibujar_caja(1.0, 0.32, 0.05)
    glPopMatrix()
    for lado in [-1, 1]:
        glPushMatrix()
        glTranslatef(lado * 0.3, -0.45, 0.56)
        glColor3f(0.05, 0.05, 0.05)
        dibujar_caja(0.2, 0.12, 0.05)
        glPopMatrix()

def dibujar_cuernos(lado, tiempo):
    pulso = (math.sin(tiempo * 2) + 1) / 2
    color_azul = (0.0, 0.5 + pulso * 0.5, 0.6 + pulso * 0.4)
    glPushMatrix()
    glTranslatef(lado * 0.9, 0.1, 0.0)
    glColor3f(*color_azul)
    dibujar_caja(0.4, 0.2, 0.2)
    glTranslatef(lado * 0.5, 0.2, 0.0)
    dibujar_caja(0.7, 0.2, 0.2)
    glTranslatef(lado * 0.1, 0.2, 0.0)
    dibujar_caja(0.2, 0.7, 0.2)
    glTranslatef(lado * 0.0, 0.3, 0.0)
    dibujar_caja(0.5, 0.2, 0.2)
    glPopMatrix()

def dibujar_cabeza(tiempo,moviendose,ataque_animado, rugido, rugido_fase, rugido_timer):
    glPushMatrix()
    if rugido and rugido_fase==2:
        t = rugido_timer/0.5
        inclinacion= bezier(t,0,60,20,25)
        glRotatef(inclinacion,1,0,0)
    elif rugido and rugido_fase==3:
        glRotatef(20,1,0,0)
    elif rugido and rugido_fase==4:
        glRotatef(25,1,0,0)
        t = min(rugido_timer/1.5,1.0)
        angulo = bezier(t,0,40,-40,0)*math.sin(rugido_timer*8)
        glRotatef(angulo,0,1,0)

    glTranslatef(0.0, 1.85, 0.1)
    if rugido and rugido_fase ==4:
        glRotatef(math.sin(rugido_timer*8)*25,0,1,0)
    elif moviendose:
        if ataque_animado:
            glRotatef(math.sin(tiempo * 12) * 12, 1, 0, 0)
        else:
            glRotatef(math.sin(tiempo*8)*12,0,1,0)
    glColor3f(0.1, 0.12, 0.15)
    dibujar_caja(1.4, 1.5, 1.1)
    dibujar_boca()
    dibujar_cuernos(-1, tiempo)
    dibujar_cuernos(1, tiempo)
    glPopMatrix()

def dibujar_brazo(lado, tiempo, ataque_animado, moviendose, rugido, rugido_fase, rugido_timer):
    glPushMatrix()
    glTranslatef(lado * 1.3, 0.9, 0.1)
    if rugido:
        if rugido_fase ==1:
            t = rugido_timer/0.8
            angulo = bezier(t,0,-200,-110,-120)
            glRotatef(angulo,1,0,0)
        elif rugido_fase ==2:
            t = rugido_timer/0.8
            angulo= bezier(t,-120,-120,200,120)
            glRotatef(angulo,1,0,0)
        elif rugido_fase == 3 or rugido_fase ==4:
            glRotatef(120,1,0,0)
    elif ataque_animado:
        glRotatef(math.sin(tiempo * 3) * 60 * lado, 1, 0, 0)
    elif moviendose:
        glRotatef(math.sin(tiempo) * 15 * lado, 1, 0, 0)

    glTranslatef(0.0,-1.1,0.0)
    glColor3f(0.1, 0.12, 0.15)
    dibujar_caja(0.8, 2.6, 0.8)
    glPopMatrix()

def dibujar_pata(lado, tiempo, ataque_animado, moviendose):
    glPushMatrix()
    glTranslatef(lado * 0.6, -0.6, 0.0)
    if ataque_animado:
        glRotatef(math.sin(tiempo * 3) * 30 * lado, 1, 0, 0)
    elif moviendose:
        glRotatef(math.sin(tiempo) * 20 * lado, 1, 0, 0)

    glTranslatef(0.0, -1.1, 0.0)
    glColor3f(0.1, 0.12, 0.15)
    dibujar_caja(0.6, 1.5, 0.9)
    glPopMatrix()

def dibujar_costillas(tiempo,rugido, rugido_fase, rugido_timer):
    pulso = (math.sin(tiempo*2)+1)/2
    color_azul = (0.0,0.5+pulso*0.5,0.6+pulso*0.4)

    glPushMatrix()
    if rugido and rugido_fase == 2:
        t = rugido_timer/0.3
        inclinacion = bezier(t,0,60,20,25)
        glRotatef(inclinacion, 1, 0, 0)
    elif rugido and rugido_fase == 3 or rugido_fase ==4:
        glRotatef(25, 1, 0, 0)


    for i in range(4):
        y = 0.6 - (i * 0.4)

        glPushMatrix()
        glTranslatef(0.0, y, 0.61)
        glColor3f(*color_azul)
        glTranslatef(-0.75, 0.0, 0.0)
        dibujar_caja(0.15, 0.12, 0.05)
        glColor3f(0.7, 0.75, 0.7)
        glTranslatef(0.3, 0.0, 0.0)
        dibujar_caja(0.5, 0.12, 0.05)
        glColor3f(0.7, 0.75, 0.7)
        glTranslatef(0.90, 0.0, 0.0)
        dibujar_caja(0.5, 0.12, 0.05)
        glColor3f(*color_azul)
        glTranslatef(0.3, 0.0, 0.0)
        dibujar_caja(0.15, 0.12, 0.05)
        glPopMatrix()
    glPopMatrix()

def dibujar_piso():
    glPushMatrix()
    glTranslatef(0.0, -2.5, 0.0)
    filas = 40
    columnas = 40
    tamano = 1.5

    for fila in range(filas):
        for col in range(columnas):
            x = (col - columnas // 2) * tamano
            z = (fila - filas // 2) * tamano
            if (fila + col) % 2 == 0:
                glColor3f(0.15, 0.15, 0.18)
            else:
                glColor3f(0.1, 0.1, 0.12)
            glPushMatrix()
            glTranslatef(x, 0.0, z)
            dibujar_caja(tamano, 0.1, tamano)
            glPopMatrix()
    glPopMatrix()

def dibujar_warden(tiempo, ataque_animado, moviendose, textura_cuerpo, rugido, rugido_fase, rugido_timer):
    dibujar_cuerpo(tiempo,textura_cuerpo, rugido, rugido_fase, rugido_timer)
    dibujar_cabeza(tiempo, moviendose,ataque_animado, rugido, rugido_fase, rugido_timer)
    dibujar_brazo(-1, tiempo, ataque_animado, moviendose, rugido, rugido_fase, rugido_timer)
    dibujar_brazo(1, tiempo, ataque_animado, moviendose, rugido, rugido_fase, rugido_timer)
    dibujar_pata(-1, tiempo, ataque_animado, moviendose)
    dibujar_pata(1, tiempo, ataque_animado,moviendose)
    dibujar_costillas(tiempo,rugido, rugido_fase, rugido_timer)

def dibujar_piso_sculk():
    glPushMatrix()
    glTranslatef(0.0,-2.5,0.0)
    filas =30
    columnas =30
    tamano=3.0

    for fila in range(filas):
        for col in range(columnas):
            x=(col-columnas//2)*tamano
            z=(fila-filas//2)*tamano
            if(fila+col)%2==0:
                glColor3f(0.0,0.15,0.18)
            else:
                glColor3f(0.0,0.1,0.13)
            glPushMatrix()
            glTranslatef(x,0.0,z)
            dibujar_caja(tamano,0.1,tamano)
            glPopMatrix()

    glPopMatrix()

def dibujar_muros():
    glColor3f(0.1, 0.1, 0.12)

    glPushMatrix()
    glTranslatef(0.0, 0.0, -40.0)
    dibujar_caja(80.0, 10.0, 1.0)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(-40.0, 0.0, -15.0)
    dibujar_caja(1.0, 10.0, 50.0)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(40.0, 0.0, -15.0)
    dibujar_caja(1.0, 10.0, 50.0)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(-13.0, 0.0, 10.0)
    dibujar_caja(54.0, 10.0, 1.0)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(13.0, 0.0, 10.0)
    dibujar_caja(54.0, 10.0, 1.0)
    glPopMatrix()

def dibujar_plataforma():
    glPushMatrix()
    glTranslatef(0.0,-1.0,-15.0)
    glColor3f(0.1, 0.1, 0.12)
    dibujar_caja(54.0,12.0,25.0)
    glPopMatrix()

def dibujar_escaleras():
    glColor3f(0.1, 0.1, 0.12)

    glPushMatrix()
    glTranslatef(3.5,0.0,14.0)
    dibujar_caja(1.0,10.0,8.0)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(-3.5, 0.0, 14.0)
    dibujar_caja(1.0, 10.0, 8.0)
    glPopMatrix()

    escalones=5
    for i in range(escalones):
        glPushMatrix()
        glTranslatef(0.0,-1.8+(i*1.5),17.0-(i*1.5))
        dibujar_caja(6.0,1.5,1.5)
        glPopMatrix()

def dibujar_puente():
    glPushMatrix()
    glTranslatef(0.0,4.2,3.5)
    glColor3f(0.1, 0.1, 0.12)
    dibujar_caja(10.0,1.5,12.0)
    glPopMatrix()

def dibujar_altar():
    glPushMatrix()
    glTranslatef(0.0,5.5,-15.0)
    glColor3f(0.4,0.4,0.42)

    glPushMatrix()
    dibujar_caja(8.0,1.0,6.0)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0.0,1.0,0.0)
    dibujar_caja(6.0,1.0,4.0)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0.0,2.0,0.0)
    dibujar_caja(4.0,1.0,3.0)
    glPopMatrix()

    glPopMatrix()

def obtener_altura(x,z):
    if -27.0 < x < 27.0 and -27.5 < z < -2.5:
        return 7.0

    if -5.0<x<5.0 and -3.0<z<9.5:
        return 6.95

    escalones = 5
    for i in range(escalones):
        z_escalon=17.0-(i*1.5)
        y_escalon=-1.8+(i*1.5)
        if -3.0 < x <3.0 and z_escalon - 0.75<z<z_escalon + 0.75:
            return y_escalon +3.0

    return 0.0

def verificar_colision(nuevo_x, nuevo_z, altura_actual):
    if altura_actual >= 4.0:
        if not (-27.0 < nuevo_x < 27.0 and -27.5 < nuevo_z < -2.5):
            if not (-5.0 < nuevo_x < 5.0 and -2.5 < nuevo_z < 9.5):
                return False

    if abs(nuevo_x) > 39.0 or abs(nuevo_z) > 39.0:
        return False

    return True

def dibujar_ciudad():
    dibujar_piso_sculk()
    dibujar_muros()
    dibujar_plataforma()
    dibujar_escaleras()
    dibujar_puente()
    dibujar_altar()


def main():
    pygame.init()
    pantalla = (900, 700)
    pygame.display.set_mode(pantalla, DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Warden 3D")
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(45, (pantalla[0] / pantalla[1]), 0.1, 50.0)
    glMatrixMode(GL_MODELVIEW)
    glEnable(GL_DEPTH_TEST)
    configurar_luz()

    clock = pygame.time.Clock()
    textura = cargar_textura("warden_textura1.png")
    textura_cuerpo=cargar_textura("cuerpo.png")

    warden_x = 0.0
    warden_z = 35.0
    warden_angulo = 180.0
    camara_distancia = 15.0
    camara_altura = 4.0
    tiempo = 0
    rugido= False
    rugido_fase = 0
    rugido_timer=0
    moviendose = False
    ataque_animado = False
    LIMITE = 40.0
    camara_angulo_h=0.0
    camara_angulo_v=20.0
    mouse_presionado= False
    mouse_ultimo_x=0
    mouse_ultimo_y=0


    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                return
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_g:
                    ataque_animado = not ataque_animado
                if evento.key == pygame.K_r:
                    if not rugido:
                        rugido = True
                        rugido_fase = 1
                        rugido_timer = 0



            if evento.type == pygame.MOUSEBUTTONDOWN:
                if evento.button ==1:
                    mouse_presionado=True
                    mouse_ultimo_x,mouse_ultimo_y = evento.pos

            if evento.type == pygame.MOUSEBUTTONUP:
                if evento.button ==1:
                    mouse_presionado=False

            if evento.type == pygame.MOUSEMOTION:
                if mouse_presionado:
                    dx=evento.pos[0]-mouse_ultimo_x
                    dy=evento.pos[1]-mouse_ultimo_y
                    camara_angulo_h +=dx*0.3
                    camara_angulo_v +=dy*0.3
                    camara_angulo_v=max(-10,min(60,camara_angulo_v))
                    mouse_ultimo_x,mouse_ultimo_y=evento.pos


        teclas = pygame.key.get_pressed()
        moviendose = False
        velocidad =0.35 if ataque_animado else 0.15

        if teclas[pygame.K_LEFT]:
            warden_angulo += 2
        if teclas[pygame.K_RIGHT]:
            warden_angulo -= 2

        if teclas[pygame.K_w]:
            nuevo_x = warden_x + math.sin(math.radians(warden_angulo)) * velocidad
            nuevo_z = warden_z + math.cos(math.radians(warden_angulo)) * velocidad
            if abs(nuevo_x) < LIMITE and abs(nuevo_z) < LIMITE:
                warden_x = nuevo_x
                warden_z = nuevo_z
            moviendose = True

        if teclas[pygame.K_s]:
            nuevo_x = warden_x - math.sin(math.radians(warden_angulo)) * velocidad
            nuevo_z = warden_z - math.cos(math.radians(warden_angulo)) * velocidad
            if abs(nuevo_x) < LIMITE and abs(nuevo_z) < LIMITE:
                warden_x = nuevo_x
                warden_z = nuevo_z
            moviendose = True

        if teclas[pygame.K_d]:
            nuevo_x = warden_x - math.cos(math.radians(warden_angulo)) * velocidad
            nuevo_z = warden_z + math.sin(math.radians(warden_angulo)) * velocidad
            if abs(nuevo_x) < LIMITE and abs(nuevo_z) < LIMITE:
                warden_x = nuevo_x
                warden_z = nuevo_z
            moviendose = True

        if teclas[pygame.K_a]:
            nuevo_x = warden_x + math.cos(math.radians(warden_angulo)) * velocidad
            nuevo_z = warden_z - math.sin(math.radians(warden_angulo)) * velocidad
            if abs(nuevo_x) < LIMITE and abs(nuevo_z) < LIMITE:
                warden_x = nuevo_x
                warden_z = nuevo_z
            moviendose = True

        if rugido:
            rugido_timer +=0.016
            if rugido_fase == 1 and rugido_timer>0.8:
                rugido_fase=2
                rugido_timer=0
            elif rugido_fase == 2 and rugido_timer>0.8:
                rugido_fase=3
                rugido_timer = 0
            elif rugido_fase == 3 and rugido_timer>-0.01:
                rugido_fase=4
                rugido_timer=0
            elif rugido_fase == 4 and rugido_timer>1.5:
                rugido= False
                rugido_fase=0
                rugido_timer=0

        cam_x = warden_x - math.sin(math.radians(warden_angulo+camara_angulo_h)) * camara_distancia
        cam_z = warden_z - math.cos(math.radians(warden_angulo+camara_angulo_h)) * camara_distancia
        cam_y = camara_altura+camara_angulo_v*0.1
        altura_warden=obtener_altura(warden_x,warden_z)


        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()
        gluLookAt(cam_x, cam_y, cam_z, warden_x, 1.0+ altura_warden, warden_z, 0, 1, 0)

        tiempo += 0.008

        dibujar_ciudad()



        glPushMatrix()
        glTranslatef(warden_x, altura_warden, warden_z)
        glRotatef(warden_angulo, 0, 1, 0)
        dibujar_warden(tiempo, ataque_animado, moviendose,textura_cuerpo,rugido,rugido_fase,rugido_timer)
        glPopMatrix()

        pygame.display.flip()
        clock.tick(120)

main()