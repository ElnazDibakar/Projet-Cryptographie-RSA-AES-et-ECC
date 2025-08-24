import math
import binascii
from Crypto.Cipher import AES
import hashlib
# Elnaz DIBAKAR


##Clé publique de Bob

certificat_de_Bob = [60556399, 26500746, 37401808, 62801572, 22253316, 9449608, 12527500, 30543545, 75470052, 34212996, 20213546, 35793299, 52120251, 8859330, 34648899, 27686037, 16253484, 47216376, 25791207, 26500746, 25698121, 75210028, 46561565, 57316898, 49916422, 74994390, 76365643, 26345519, 19234836, 68310228, 62818858, 70631913 ]

e_AC = 1625
n_AC = 76738307

############################## Convertir le message chiffré en ascii
'''
on va utiliser RSA pour dechiffree le message :on applique pour chaque nombre (certificat_de_Bob[i] ** e_AC) % n_AC et puis en va convertir le message chiffré en ascii
'''
for i in range(0, len(certificat_de_Bob)):
    message = (certificat_de_Bob[i] ** e_AC) % n_AC
    message = bin(message) #bin : renvoie la chaîne binaire équivalente à l'entier donné
    message = str(message) #str: Tous les types de données peuvent être convertis en chaîne
    binaire_int = int(message, 2)
    bit_numero = binaire_int.bit_length() + 7 // 8
    binaire_tableau = binaire_int.to_bytes(bit_numero, "big")
    texte_ascii = binaire_tableau.decode()

    print(texte_ascii , end = '')
print ("\n")

##################Clé privée de Bob e_B d=1 [phi_n]
'''
pour la Clé privée de Bob d'abord on va trouver 2 facteur premier de n_B "on sais que n construit deux grand nombres premier  et le produit 2 nombre premier est aussi premier ", puis on peut facilement calculer phi_n.
la Clé privée de Bob est l'inverse de e_B et phi_n, pour trouver l'inverse, d'abord on va trouver les coefficients de Bezout en utilisant la fonction egcd(a, b) et avec la fonction modinv(a, m) on va trouver l'inverse tel que 0<=d<Phi_n
'''
e_B= 1711
n_B= 2196631337

#on va chercher les facteur premiere de n_B
def factorsPrime(n):
	#nombre pair divisible
	while n % 2 == 0:
		print (2),
		n = n / 2
	#nombre est devenu impare
	for i in range(3,int(math.sqrt(n))+1,2):
		while (n % i == 0):
			print (i)
			n = n / i
	if n > 2:
		print (n)
print("facteur premier de n_B: ")
factorsPrime(n_B)
print ("\n")
#n_B=p * q deux nb première p=46601 et q=47137
#on sais que phi(n) avec n=p*q(deux nombre peremier) egual (p-1)*(q-1)
Phi_n = (46601-1)*(47137-1)
#pour trouver les coefficient de bezout au+bv=pgcd(a,b)
def egcd(a, b):
    if a == 0:#si a=0 bv=b car pgcd(0,b)=b donc v=1
        return (b, 0, 1)
    if b == 0:#si b=0 au=a car pgcd(a,0)=a donc u=1
        return (a, 1, 0)
    else:
        g, v, u = egcd(b % a, a)
        return (g, u - (b // a) * v, v)#g=pgcd(a,b)


def modinv(a, m):
    g, x, y = egcd(a, m)
    if g != 1:#si a et m premier entre eux ils sont inversible c_a_d pgcd(a,m)!=1
        raise Exception('l\inverse modulaire n\existe pas')
    else:
        return x % m # 0<=x<m c-a-d x dois etre mod m

print("cle prive : ", modinv(1711,Phi_n))
print ("\n")


#####################################################cardinale
'''
d'abord on va ajouter le point à l'infini O dans la liste point et puis on va verifier tous les nombres entiers moins de p=24247 pour x et y, si  (x^3 +ax+b mod n == y^2 mod n) donc on va ajouter dans la liste des points
pour le cardinal il suffit de compter la taille de liste des pointes
'''
def cardinall(a,b,n):
	point=[]
	point.append(None)# le point à l'infini O "intersection de toutes les droites verticales"
	for x in range (n):
		for y in range(n):
			droite = (pow(x, 3) + (a*x) + b) % n  #x^3 +ax+b mod n
			gauch = pow(y,2) % n # y^2 mod n
			if (droite==gauch ):
				point.append((x,y))
	
	return len(point)

#########################Ordonnée du point G 
'''
pour trouver le point g=(8,..), d'abord on a mis y=1 et calculer (y^2 mod n) et (x^3 +6x+5 mod n) si elles sont egales, alors an as trouver le piont, sinons on va ajouter une valeur à y et  on va re-verifier, on va continuer pour trouver la bonne reponse
'''
# base point is a point that will satisfy on the curve equation
def Point(x, n):
    y = 1
    gauch = pow(y,2) % n # y^2 mod n
    droite = (pow(x, 3) + (6*x) + 5) % n # x^3 +6x+5 mod n
    while gauch != droite:#en deux côte de equation on doit etre la même repode
        y += 1
        gauch = pow(y,2) % n # y^2 mod n
    return (x,y)
g=Point(8, 24247)
print("Ordonnée du point G: ", g)
print ("\n")

##################################################valeur de a
'''
on va definir les regles suivantes pour ecrire la fonction addPointCurve
0+0=0
(x,y)+(0,0)=(x,y)
(x,y)+(x,-y)=0
si x1=x2 k=(3*x1^2+a)/2*y1 mod p
si x1!=x2 k=(y2-y1)*modinverse(x1-x2) mod p
et a la fin on va calculer x3 et y3 comme: x3=(k^2-x1-x2) mod p    y3=k(x1-x3)-y1 mod p
pour la fonction multiPointCurve on va utiliser la fonction addPointCurve car 3*p=p+p+p
'''
def addPointCurve (point1, point2, a, b, n):
    # Addition
    if point1[0] == 0 and point1[1] == 0: return point2 #(0,0)+(x,y)=(x,y)
    if point2[0] == 0 and point2[1] == 0: return point1 #(x,y)+(0,0)=(x,y)
    if point1[0] == point2[0] and (point1[1] != point2[1] or point1[1] == 0): return [0,0]
    if point1[0] == point2[0]:k = (3 * point1[0] * point1[0] + a) * modInv(2 * point1[1], n)[0] % n #x1=x2
    else:k = (point2[1] - point1[1]) * modInv(point2[0] - point1[0], n)[0] % n #x1!=x2
    x = (k * k - point1[0] - point2[0]) % n
    y = (k * (point1[0] - x) - point1[1]) % n
    return [x, y]

def multiPointCurve (point, fois, a, b, n):
    # Produit
    r = [0,0]
    q = point
    while fois > 0:
        if (fois & 1) == 1:
            r = addPointCurve(r, q, a, b, n)
        fois, q = fois >> 1, addPointCurve(q, q, a, b, n)
    return r


def modInv (a, b):
    x,y = [0, 1]
    if (a % b) != 0:
        x,y = modInv(b, (a % b))
        x,y = [y, x-y*int(a/b)]
    return [x,y]
a = 6
b = 5
n = 24247
g=[8,4213]     
#aG=G+G+...+G
'''
pour calculer a "nbr de fois qui G addition avec G" on utilise un point temp=G on va additionner jusqu'on obtient le piont (14062,9152)
'''
temp = multiPointCurve(g,1, a, b, n)#on as fait une fois addition par fonction multiPointCurve pour construis le point temp=G
aa = 1#nb de fois addition
while (temp!=[14062,9152]):#aG=(14062,9152)
	temp = addPointCurve (g,temp, a, b, n)
	aa += 1
print("le vzleur de  a: ", aa)

print ("\n")
#################################orde de G
'''
pour calculer l'orde de G on utilise un point temp2=G on va additionner jusqu'on obtient le piont (0,0)
'''
temp2 = multiPointCurve(g,1, a, b, n)#on as fait une fois addition par fonction multiPointCurve pour construis le point temp2=G
k = 1 #nb de fois addition
while (temp2!=[0,0]): #kG=O
	temp2 = addPointCurve (g,temp2, a, b, n)
	k += 1
print("le premier entier non nul  k: ", k)
print ("\n")
#########################################valeur de b 
'''
pour calculer b "nbr de fois qui G addition avec G" on utilise un point temp3=G on va additionner jusqu'on obtient le piont [5759,10654]
'''
temp3 = multiPointCurve(g,1, a, b, n)#on as fait une fois addition par fonction multiPointCurve pour construis le point temp3=G
bb = 1#nb de fois addition
while (temp3 != [5759,10654]):
	temp3 = addPointCurve (g,temp3, a, b, n)
	bb += 1
print("Alice Private Key: ", bb)
print ("\n")
#####################################Abscisse x du secret partagé abG
'''
apres calculer a et b "clé privée Bob et Alice" on peut facilement trouver abG avec la fonction  multiPointCurve
'''

#secret partagé x de bob ,clé privée bob fois clé publique alice
yG = multiPointCurve( (5759,10654),1155, a, b, n)
print("shared secret abG=(x,y)= ", yG)
#secret partagé x de Alice ,clé privée Alice fois clé publique Bob et dans les deux cas, x doit être identique 
yG = multiPointCurve( (14062,9152),1815, a, b, n)
print("shared secret abG=(x,y)= ", yG)

print("Abscisse x du secret partagé abG=(x,y) :", yG[0])
print ("\n")
################################Message clair de Bob
'''
on va utiliser la AES en ligne 
'''
#converts hex en byte
IV = bytes.fromhex("00000000000000000000000000000000")
key = bytes.fromhex("00000000000000000000000000000799")#la clé en hexadécima 1945=0799
ciphertext = bytes.fromhex("32801a3fc3a30f91cd49e76811054feb2e599aa6fc32aa2d981daf5db60b2cb631b85955cb2bb310544479d93c87adab82b82f3ffe033f17d326df144b026288810715b1969bdce77aed6209fd4da152")
cipher = AES.new(key, AES.MODE_CBC, IV)
plaintext = cipher.decrypt(ciphertext)
print("Message clair de Bob : ",plaintext)
print ("\n")
##################################Message de Bob altéré et chiffré  
ciphertext  = b'Rendez-vous le 10/1/2022 a 11h00 sur le parvis de la cathedrale de Strasbourg\x00\x00\x00'
IV = bytes.fromhex("00000000000000000000000000000000")
key = bytes.fromhex("00000000000000000000000000000799")
cipher = AES.new(key, AES.MODE_CBC, IV)
ct_bytes = cipher.encrypt(ciphertext)
print("Message de Bob altéré et chiffré : ", binascii.b2a_hex(ct_bytes))
print ("\n")    
################################Signature de ce message
'''
 on decoupe le hash (SHA256) du message altéré clair en blocs de 3,et puis les chiffres de chaque bloc déchiffré avec RSA en utilisant la clé privée de Bob d_B
'''
#on utilise la cle private de Bob pour RSA 
message_altere = b"Rendez-vous le 10/1/2022 a 11h00 sur le parvis de la cathedrale de Strasbourg"
d_B = 437766991 
n_B = 2196631337
def decoupehash(hashDigest):
    binary = ""
    for i in hashDigest:
        hashDigest_suffix = str(bin(i)[2:])
        hashDigest_prefix = "0" * (8 - len(hashDigest_suffix))
        binary += hashDigest_prefix + hashDigest_suffix
    l = []
    for i in range(0, len(binary) - (len(binary) % 24), 24):l += [int(binary[i:i+24], 2)]
    l += [int(binary[(len(binary) // 24) * 24:] + ("0" * (24 - (len(binary) % 24))), 2)]
    return l

def chiffreAvecRSA(nombresdicimal , d_B, n_B):
    for i, valeur in enumerate(nombresdicimal):
        nombresdicimal[i] = pow(valeur,d_B,n_B)
    return nombresdicimal 
hash_decoupe = decoupehash((hashlib.sha256(message_altere)).digest())
nombresdicimal = chiffreAvecRSA(hash_decoupe, d_B, n_B)
print("Signature de ce message :" ,nombresdicimal)

