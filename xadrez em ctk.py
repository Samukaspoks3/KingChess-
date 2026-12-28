import customtkinter as ctk
from pathlib import Path
from PIL import Image, ImageDraw
import winsound
import os
import time


# Criação do tabuleiro 


class jogo_xadrez:
    def __init__(self):
        self.estados=True
        
        self.janela = ctk.CTk()
        self.janela.geometry("640x750")
        self.janela.resizable(False,False)
        self.janela.title("Kinchess")



        self.en_passant=None
        self.Roques_realizados=set()



        Image.open(Path(__file__).parent / "Logo_Xadrez.png").save(Path(__file__).parent / "Logo.ico")
        self.janela.iconbitmap(Path(__file__).parent / "Logo.ico")

        self.frame_grid=ctk.CTkFrame(self.janela, width=640, height=640)
        self.frame_grid.place(x=0,y=110)

        self.lado=["Turno das peças pretas","Turno das peças brancas"]
        self.num_lado=0

        self.frame_text_turno=ctk.CTkLabel(self.janela, fg_color="#3B2A20", width=640, height=110, text="As peças brancas começam", font=ctk.CTkFont(family="Georgia", size=24, weight="bold"),text_color="#F5E6C8", border_color="White",border_width=3)
        self.frame_text_turno.place(x=0,y=5)


        self.quadrados=[]
        self.peças=[
            ["t","c","b","r","d","b","c","t"],
            ["p","p","p","p","p","p","p","p"],
            ["V","V","V","V","V","V","V","V"],
            ["V","V","V","V","V","V","V","V"],
            ["V","V","V","V","V","V","V","V"],
            ["V","V","V","V","V","V","V","V"],
            ["P","P","P","P","P","P","P","P"],
            ["T","C","B","R","D","B","C","T"],
                   ]
        
        pasta = Path(__file__).parent
        arquivos = {
            "P": "peao_preto.png",  "p": "peao_branco.png", 
            "B": "bispo_preto.png", "b": "bispo_branco.png",
            "T": "torre_preta.png", "t": "torre_branca.png",
            "C": "cavalo_preto.png", "c": "cavalo_branco.png",
            "D": "rainha_preta.png", "d": "rainha_branca.png",
            "R": "rei_preto.png",    "r": "rei_branco.png",
        }
        self.imagens = {
            letra: ctk.CTkImage(light_image=Image.open(pasta / nome), size=(64, 64))
            for letra, nome in arquivos.items()
        }


        self.criação_peças_e_tabuleiro()
        self.girar_tabuleiro()


        # ---------------------


       

        # T=TORRE
        # C=CAVALO
        # B=BISPO
        # D=DAMA //RAINHA
        # R=REI 
        # P=PIÃO
        # V=VAZIO

        # Maiúsculas Peças Pretas
        # Minúsculas Peças Brancas
        
        self.fim=False
        self.reiniciar=False


        self.janela.mainloop()


    
    def guardar_select(self,n):
        if self.fim or not self.estados:
            return
        if self.cédula_selecionada=="":
            self.cédula_selecionada=n
            self.quadrados[self.cédula_selecionada].configure(border_color="#F6F669", border_width=4)
        else:
            verificar_tabuleiro_peças=[linha_matriz.copy() for linha_matriz in self.peças]
            novo_en_passant=None
            roques_antes=self.Roques_realizados.copy()

            linha=self.cédula_selecionada//8
            coluna=self.cédula_selecionada%8
            peça_selecionada=self.peças[linha][coluna] 


            
            if peça_selecionada in "pcbtdr" and self.num_lado%2==0 or peça_selecionada in "PCBTDR" and self.num_lado%2!=0:
                
                if peça_selecionada in ["P","p"]:
                    
                    if peça_selecionada=="P":
                        posição_anterior="P" 
                        casas_andar=self.cédula_selecionada-8
                
                    else:
                        posição_anterior="p"
                        casas_andar=self.cédula_selecionada+8 
                          



                    p=self.peças[n//8][n%8]
                    posição_anterior=self.peças[linha][coluna]

                    linha_inicial = 6 if posição_anterior=="P" else 1
                    duas_casas = casas_andar - 8 if posição_anterior=="P" else casas_andar + 8

                    passo_duplo = (linha == linha_inicial and n == duas_casas and self.peças[casas_andar//8][coluna] == "V")

                    if (n == casas_andar or passo_duplo) and p == "V":
                        novo_en_passant=(casas_andar, n) if passo_duplo else None
                        
                        self.peças[n//8][n%8]=posição_anterior

                        self.quadrados[self.cédula_selecionada].configure(text="") 
                        self.peças[linha][coluna]="V"

                        self.tocar_som("Mover_peça.wav")

                        self.quadrados[n].configure(text="", image=self.quadrados[self.cédula_selecionada].cget("image")) 
                        self.quadrados[self.cédula_selecionada].configure(image=None)
                    
                    inimigos = "pcbtdr" if posição_anterior=="P" else "PCBTDR"
                    
                    if n in [casas_andar-1, casas_andar+1] and abs(n%8-coluna)==1 and p in list(inimigos): # Verificar se na próxima casa a peça vai poder matar e mudar a sua posição para uma casa na diagonal do pião
                        
                        self.peças[n//8][n%8]=posição_anterior
                        self.peças[linha][coluna]="V"
                        self.quadrados[n].configure(text="", image=self.imagens[posição_anterior])

                        self.quadrados[self.cédula_selecionada].configure(text=None, image=None)
                        self.tocar_som("Som_eliminação.wav")

                    elif (
                        self.en_passant is not None
                        and n == self.en_passant[0]
                        and p == "V"
                        and n in [casas_andar-1, casas_andar+1] and abs(n%8-coluna)==1
                    ):
                        casa_peao = self.en_passant[1]

                        # Remove o peão adversário
                        self.peças[casa_peao//8][casa_peao%8] = "V"

                        # Move o peão capturador
                        self.peças[n//8][n%8] = posição_anterior
                        self.peças[linha][coluna] = "V"

                        # Atualiza a interface
                        self.quadrados[casa_peao].configure(text=None, image=None)
                        self.quadrados[n].configure(
                            text="", image=self.imagens[posição_anterior]
                        )
                        self.quadrados[self.cédula_selecionada].configure(
                            text=None, image=None
                        )

                        self.tocar_som("Som_eliminação.wav")



                elif peça_selecionada in ["C","c"]:

                    nova_linha = n // 8
                    nova_coluna = n % 8

                    andou_linha = abs(nova_linha - linha)
                    andou_coluna = abs(nova_coluna - coluna)

                    moveu_em_L = (andou_linha==2 and andou_coluna==1) or (andou_linha==1 and andou_coluna==2)
                    
                    destino = self.peças[nova_linha][nova_coluna]
                   
                    inimigo = destino!="V" and destino.isupper()!=peça_selecionada.isupper()

                    if moveu_em_L and (destino=="V" or inimigo):

                        self.peças[nova_linha][nova_coluna] = peça_selecionada
                        self.peças[linha][coluna] = "V"
                        self.quadrados[n].configure(text="", image=self.imagens[peça_selecionada])
                        
                        self.quadrados[self.cédula_selecionada].configure(text=None, image=None)

                        if inimigo:
                            self.tocar_som("Som_eliminação.wav")
                        else:
                            self.tocar_som("Mover_peça.wav")

                elif peça_selecionada  in ["T","t"]:

                    direções_torre=[]

                    inimigos = "pcbtdr" if peça_selecionada=="T" else "PCBTDR"
                    verificar_torre=[
                        [(1,0)], # Linha,coluna
                        [(-1,0)],
                        [(0,+1)],
                        [(0,-1)],
                        ]
                    
                    for i in range(4):
                        nova_linha = linha
                        nova_coluna = coluna
                        moveu_em_diagonal=""                  # Aux irá guardar a peça de cada quadrado, até achar uma peça útil, ou seja, o final do movimento da linha.

                        for j in range(8):                # Irá tentar todas as possibilidades para todos os lados
                            nova_linha += verificar_torre[i][0][0]
                            nova_coluna += verificar_torre[i][0][1]
                            if not (0 <= nova_linha < 8 and 0 <= nova_coluna < 8):
                                break
                            moveu_em_diagonal=self.peças[nova_linha][nova_coluna]
                            if moveu_em_diagonal in inimigos:
                                direções_torre.append(nova_linha*8 + nova_coluna)
                                break
                            elif moveu_em_diagonal == "V":
                                direções_torre.append(nova_linha*8 + nova_coluna)
                            else:
                                break

                    if n in direções_torre:
                        matou = self.peças[n//8][n%8] != "V"

                        self.peças[n//8][n%8] = peça_selecionada
                        self.peças[linha][coluna] = "V"
                        
                        self.quadrados[n].configure(text="", image=self.imagens[peça_selecionada])
                        self.quadrados[self.cédula_selecionada].configure(text=None, image=None)
                        self.tocar_som("Som_eliminação.wav" if matou else "Mover_peça.wav")
                        


        



                elif peça_selecionada in ["B","b"]:

                    direções_bispo=[]

                    inimigos = "pcbtdr" if peça_selecionada=="B" else "PCBTDR"
                    verificar_bispo=[
                        [(1,1)], # Linha,coluna
                        [(-1,-1)],
                        [(-1,1)],
                        [(+1,-1)],
                        ]
                    
                    for i in range(4):
                        nova_linha = linha
                        nova_coluna = coluna
                        moveu_em_diagonal=""                  # Aux irá guardar a peça de cada quadrado, até achar uma peça útil, ou seja, o final do movimento da linha.

                        for j in range(8):                # Irá tentar todas as possibilidades para todos os lados
                            nova_linha += verificar_bispo[i][0][0]
                            nova_coluna += verificar_bispo[i][0][1]
                            if not (0 <= nova_linha < 8 and 0 <= nova_coluna < 8):
                                break
                            moveu_em_diagonal=self.peças[nova_linha][nova_coluna]
                            if moveu_em_diagonal in inimigos:
                                direções_bispo.append(nova_linha*8 + nova_coluna)
                                break
                            elif moveu_em_diagonal == "V":
                                direções_bispo.append(nova_linha*8 + nova_coluna)
                            else:
                                break

                    if n in direções_bispo:
                        matou = self.peças[n//8][n%8] != "V"

                        self.peças[n//8][n%8] = peça_selecionada
                        self.peças[linha][coluna] = "V"
                        
                        self.quadrados[n].configure(text="", image=self.imagens[peça_selecionada])
                        self.quadrados[self.cédula_selecionada].configure(text=None, image=None)
                        self.tocar_som("Som_eliminação.wav" if matou else "Mover_peça.wav")

                elif peça_selecionada in ["D","d"]:
            
                    direções_rainha=[]

                    inimigos = "pcbtdr" if peça_selecionada=="D" else "PCBTDR"
                    verificar_rainha=[
                        [(1,0)], 
                        [(-1,0)],
                        [(0,+1)],
                        [(0,-1)],

                        [(1,1)], 
                        [(-1,-1)],
                        [(-1,1)],
                        [(+1,-1)],
                        ]
                                     
                    
                    for i in range(8):
                        nova_linha = linha
                        nova_coluna = coluna
                        moveu_em_rainha=""                  # Aux irá guardar a peça de cada quadrado, até achar uma peça útil, ou seja, o final do movimento da linha.

                        for j in range(8):                # Irá tentar todas as possibilidades para todos os lados
                            nova_linha += verificar_rainha[i][0][0]
                            nova_coluna += verificar_rainha[i][0][1]
                            if not (0 <= nova_linha < 8 and 0 <= nova_coluna < 8):
                                break
                            moveu_em_rainha=self.peças[nova_linha][nova_coluna]
                            if moveu_em_rainha in inimigos:
                                verificar_rainha.append(nova_linha*8 + nova_coluna)
                                break
                            elif moveu_em_rainha == "V":
                                verificar_rainha.append(nova_linha*8 + nova_coluna)
                            else:
                                break

                    if n in verificar_rainha:
                        matou = self.peças[n//8][n%8] != "V"

                        self.peças[n//8][n%8] = peça_selecionada
                        self.peças[linha][coluna] = "V"
                        
                        self.quadrados[n].configure(text="", image=self.imagens[peça_selecionada])
                        self.quadrados[self.cédula_selecionada].configure(text=None, image=None)
                        self.tocar_som("Som_eliminação.wav" if matou else "Mover_peça.wav")



                elif peça_selecionada in ["R","r"]: 
                    talvez_torre=None
                    torre = "t" if peça_selecionada=="r" else "T"

                    inimigos = "pcbtdr" if peça_selecionada=="R" else "PCBTDR"
                    verificar_rei=[
                        [(1,0)], # Torre
                        [(-1,0)],
                        [(0,+1)],
                        [(0,-1)],

                        [(1,1)], # Bispo
                        [(-1,-1)],
                        [(-1,1)],
                        [(+1,-1)],
                        ]
                                        
                    
                    if self.cédula_selecionada not in self.Roques_realizados and n not in self.Roques_realizados:
                        talvez_torre = self.peças[n//8][n%8]

                        if coluna==3 and linha in [0,7] and n//8==linha and n%8 in [0,7] and talvez_torre==torre:

                            passo = -1 if n%8==0 else 1    
                            caminho_livre = True

                            for c in range(coluna+passo, n%8, passo):   
                                if self.peças[linha][c] != "V":
                                    caminho_livre = False
                                    break

                            if caminho_livre and self.roque_seguro(linha, coluna, passo):
                                rei_vai = coluna + 2*passo     # 1 ou 5
                                torre_vai = coluna + passo     # 2 ou 4

                                self.peças[linha][coluna] = "V"
                                self.peças[linha][n%8] = "V"
                                self.peças[linha][rei_vai] = peça_selecionada
                                self.peças[linha][torre_vai] = torre

                                self.quadrados[self.cédula_selecionada].configure(text="", image=None)
                                self.quadrados[n].configure(text="", image=None)
                                self.quadrados[linha*8 + rei_vai].configure(text="", image=self.imagens[peça_selecionada])
                                self.quadrados[linha*8 + torre_vai].configure(text="", image=self.imagens[torre])

                                self.tocar_som("Mover_peça.wav")
                                self.Roques_realizados.add(peça_selecionada)

                    if not (coluna==3 and linha in [0,7] and n//8==linha and n%8 in [0,7] and talvez_torre==torre):
                        for i in range(8):
                            nova_linha = linha
                            nova_coluna = coluna
                            direções_rei=""                  # Aux irá guardar a peça de cada quadrado, até achar uma peça útil, ou seja, o final do movimento da linha.

                            for j in range(1):                # Irá tentar todas as possibilidades para todos os lados
                                nova_linha += verificar_rei[i][0][0]
                                nova_coluna += verificar_rei[i][0][1]
                                if not (0 <= nova_linha < 8 and 0 <= nova_coluna < 8):
                                    break
                                direções_rei=self.peças[nova_linha][nova_coluna]
                                if direções_rei in inimigos:
                                    verificar_rei.append(nova_linha*8 + nova_coluna)
                                    break
                                elif direções_rei == "V":
                                    verificar_rei.append(nova_linha*8 + nova_coluna)
                                else:
                                    break

                        if n in verificar_rei:
                            matou = self.peças[n//8][n%8] != "V"

                            self.peças[n//8][n%8] = peça_selecionada
                            self.peças[linha][coluna] = "V"
                            
                            self.quadrados[n].configure(text="", image=self.imagens[peça_selecionada])
                            self.quadrados[self.cédula_selecionada].configure(text=None, image=None)
                            self.tocar_som("Som_eliminação.wav" if matou else "Mover_peça.wav")



                self.quadrados[self.cédula_selecionada].configure(border_color="Black",border_width=2)
                self.cédula_selecionada=""
                cor = "brancas" if self.num_lado%2==0 else "pretas"   
        
                if self.peças==verificar_tabuleiro_peças:
                    pass         
                        
                elif self.esta_em_xeque(cor):
                    self.peças = verificar_tabuleiro_peças     
                    self.Roques_realizados = roques_antes
                    self.voltar_sabotagem_rei()

                else:
                    self.emitir_som()
                    self.en_passant=novo_en_passant
                    self.Roques_realizados.update({linha*8 + coluna, n})

                    if peça_selecionada in ["p","P"] and n//8 in [0,7]:
                        opcoes = ["d","t","b","c"] if peça_selecionada=="p" else ["D","T","B","C"]
                        self.balao = self.mostrar_balao(opcoes, n)
                    
                    self.frame_text_turno.configure(text=self.lado[self.num_lado]) 

                    if self.num_lado%2!=0:
                        self.frame_text_turno.configure(text_color="#F4F1EA", border_color="#F4F1EA")
                        self.num_lado+=1

                    else:
                        self.frame_text_turno.configure(text_color="black", border_color="black")
                        self.num_lado-=1

                    self.fim_de_turno()

                tem_rei_preto = any("R" in linha_nova for linha_nova in self.peças)
                tem_rei_branco = any("r" in linha_nova for linha_nova in self.peças)
    
                if not (tem_rei_preto and tem_rei_branco):
                    vencedor = "pretas" if tem_rei_preto else "brancas"
                    self.frame_text_turno.configure(text=f"As peças {vencedor} ganharam", text_color="#8FD16A", border_color="#8FD16A")
                    self.fim=True
                    self.janela.after(3000, lambda: self.contagem(5))


            else:
                self.quadrados[self.cédula_selecionada].configure(border_color="Black", border_width=2)
                self.cédula_selecionada=""


    def criação_peças_e_tabuleiro(self):

        white_black=1
        numer_cedula=0
        for i in range(8):
            for j in range(8):
                quadrado=ctk.CTkButton(self.frame_grid,width=80, height=80,corner_radius=0, command=lambda n=numer_cedula: self.guardar_select(n),border_color="black",border_width=2, text=None, text_color="Purple")

                if white_black%2!=0:
                    quadrado.configure(fg_color="#EEEED2")
                else:
                    quadrado.configure(fg_color="#769656")

                quadrado.configure(hover_color=quadrado.cget("fg_color"))
                if j!=7:            
                    white_black+=1

                peca = self.peças[i][j]
                if peca in self.imagens:
                    quadrado.configure(image=self.imagens[peca], text="")

                self.quadrados.append(quadrado)
                numer_cedula+=1
                

        self.cédula_selecionada=""
    def esta_em_xeque(self, cor):
        branco = cor=="brancas"
        rei = "r" if branco else "R"
        # peças do adversário (maiúsculas = pretas, minúsculas = brancas)
        
        peao, cavalo, bispo, torre, dama, rei_inimigo = "PCBTDR" if branco else "pcbtdr"
        casa_rei = next(((l, c) for l in range(8) for c in range(8) if self.peças[l][c]==rei), None)
        if casa_rei is None:
            return False
        linha, coluna = casa_rei

        def peça_em(line, column):
            return self.peças[line][column] if 0 <= line < 8 and 0 <= column < 8 else None

        # Peão: ataca na diagonal
        linha_peao = linha+1 if branco else linha-1
        if peao in (peça_em(linha_peao, coluna-1), peça_em(linha_peao, coluna+1)):
            return True

        # Cavalo: movimento em L
        for dl, dc in [(2,1),(2,-1),(-2,1),(-2,-1),(1,2),(1,-2),(-1,2),(-1,-2)]:
            if peça_em(linha+dl, coluna+dc)==cavalo:
                return True

        # Torre, bispo, dama e rei: anda em cada direção até achar uma peça
        retas = [(1,0),(-1,0),(0,1),(0,-1)]
        diagonais = [(1,1),(-1,-1),(-1,1),(1,-1)]
        for dl, dc in retas + diagonais:
            atacantes = [torre, dama] if (dl, dc) in retas else [bispo, dama]
            for passo in range(1, 8):
                peça = peça_em(linha+dl*passo, coluna+dc*passo)
                if peça=="V":
                    continue
                if peça in atacantes or (peça==rei_inimigo and passo==1):
                    return True
                break
        return False



    def contagem    (self, segundos):
        if segundos==0:
            self.reiniciar=True
            self.janela.destroy()
            return
        self.frame_text_turno.configure(text=f"O Próximo jogo começa em: {segundos}")
        self.janela.after(1000, lambda: self.contagem(segundos-1))



    def tocar_som(self, nome):
        self.som_pendente = nome

    def emitir_som(self):
        caminho = Path(__file__).parent / self.som_pendente
        winsound.PlaySound(str(caminho), winsound.SND_FILENAME | winsound.SND_ASYNC)



    def girar_tabuleiro(self):

        for n, quadrado in enumerate(self.quadrados):
            i, j = n//8, n%8

            if self.num_lado%2==0:   
                quadrado.grid(row=7-i, column=7-j)

            else:                      
                quadrado.grid(row=i, column=j)



    def voltar_sabotagem_rei(self):
        for n, quadrado in enumerate(self.quadrados):
            peça = self.peças[n//8][n%8]
            quadrado.configure(text="", image=self.imagens.get(peça))



    def casas_possiveis(self, linha, coluna):
        peça = self.peças[linha][coluna]
        tipo = peça.lower()
        casas = []

        def inimiga(l, c):
            alvo = self.peças[l][c]
            return alvo!="V" and alvo.isupper()!=peça.isupper()

        def dentro(l, c):
            return 0 <= l < 8 and 0 <= c < 8

        if tipo=="p":
            distancia = 1 if peça=="p" else -1
            inicial = 1 if peça=="p" else 6
            if dentro(linha+distancia, coluna) and self.peças[linha+distancia][coluna]=="V":
                casas.append((linha+distancia, coluna))

                if linha==inicial and self.peças[linha+2*distancia][coluna]=="V":
                    casas.append((linha+2*distancia, coluna))

            for c in (coluna-1, coluna+1):

                if dentro(linha+distancia, c):
                    en_passant = self.en_passant is not None and self.en_passant[0]==(linha+distancia)*8+c
                    
                    if inimiga(linha+distancia, c) or en_passant:
                        casas.append((linha+distancia, c))
            return casas

        retas = [(1,0),(-1,0),(0,1),(0,-1)]
        diagonais = [(1,1),(-1,-1),(-1,1),(1,-1)]
        cavalo = [(2,1),(2,-1),(-2,1),(-2,-1),(1,2),(1,-2),(-1,2),(-1,-2)]
        direções = {"t": retas, "b": diagonais, "d": retas+diagonais, "r": retas+diagonais, "c": cavalo}[tipo]
        alcance = 1 if tipo in ["r","c"] else 7

        for dl, dc in direções:
            for passo in range(1, alcance+1):
                l, c = linha+dl*passo, coluna+dc*passo
                if not dentro(l, c):
                    break
                if self.peças[l][c]=="V":
                    casas.append((l, c))
                    continue
                if inimiga(l, c):
                    casas.append((l, c))
                break
        return casas



    def fim_de_turno(self):

        if self.estados:
            self.janela.after(680, self.girar_tabuleiro)

            cor = "brancas" if self.num_lado%2==0 else "pretas"
            em_xeque = self.esta_em_xeque(cor)

            sem_saida = not self.tem_saida(cor)

            if sem_saida or self.material_insuficiente():
                if sem_saida and em_xeque:
                    vencedor = "pretas" if cor=="brancas" else "brancas"
                    texto = f"Xeque-mate! As peças {vencedor} ganharam"
                elif sem_saida:
                    texto = "Empate por afogamento"
                else:
                    texto = "Empate por material insuficiente"
                self.frame_text_turno.configure(text=texto, text_color="#8FD16A", border_color="#8FD16A")

                self.fim=True
                self.janela.after(3000, lambda: self.contagem(5))
            elif em_xeque:
                self.frame_text_turno.configure(text=f"Xeque! Turno das peças {cor}")
        else:
            pass



    def tem_saida(self, cor):

        for linha in range(8):
            for coluna in range(8):
                peça = self.peças[linha][coluna]
                if peça=="V" or peça.islower()!=(cor=="brancas"):
                    continue

                for l, c in self.casas_possiveis(linha, coluna):
                    copia = [fileira.copy() for fileira in self.peças]

                    # en passant: tira também o peão capturado
                    if peça.lower()=="p" and c!=coluna and self.peças[l][c]=="V":
                        self.peças[linha][c] = "V"

                    self.peças[l][c] = peça
                    self.peças[linha][coluna] = "V"
                    continua_em_xeque = self.esta_em_xeque(cor)
                    self.peças = copia

                    if not continua_em_xeque:
                        return True
        return False



    def imagem_balao(self, quantidade, direita, tam=70, ponta=24, cor=(0,0,0,0), borda="#F5E6C8"):
        largura, altura = ponta + quantidade*tam + 8, tam + 8
        img = Image.new("RGBA", (largura, altura), (0,0,0,0))
        d = ImageDraw.Draw(img)

        d.rounded_rectangle((ponta, 0, largura-1, altura-1), radius=10, fill=cor, outline=borda, width=3)

        meio = altura//2
        d.polygon([(0,meio), (ponta+3,meio-18), (ponta+3,meio+18)], fill="#3B2A20")  # ← preenchimento da ponta em marrom
        d.line([(ponta+2,meio-18), (0,meio), (ponta+2,meio+18)], fill=borda, width=3)

        if direita:
            img = img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

        return ctk.CTkImage(light_image=img, size=(largura, altura))

    def mostrar_balao(self, pecas, n):
            self.estados = False
            
            info = self.quadrados[n].grid_info()
            lin, col = int(info["row"]), int(info["column"])

            largura = 24 + len(pecas)*70 + 8
            direita = col >= 4
            inicio = 4 if direita else 28

            balao = ctk.CTkToplevel(self.janela)
            balao.overrideredirect(True)

            quadrado = self.quadrados[n]
            escala = quadrado.winfo_width() / 80
            x_tela = quadrado.winfo_rootx() - int(largura * escala) if direita else quadrado.winfo_rootx() + quadrado.winfo_width()
            y_tela = quadrado.winfo_rooty() + int(1 * escala)
            balao.geometry(f"{largura}x78+{x_tela}+{y_tela}")

            balao.wm_attributes("-transparentcolor", "#000001")
            ctk.CTkLabel(balao, text="", image=self.imagem_balao(len(pecas), direita), fg_color="#000001").place(x=0, y=0)

            for i, letra in enumerate(pecas):
                    self.botao = ctk.CTkButton(
                        balao,
                        width=70,
                        height=70,
                        text="",
                        image=self.imagens[letra],
                        command=lambda selecionada=letra: self.peao_promocao(selecionada, n),
                        fg_color="transparent",
                        bg_color="#3B2A20",
                        hover_color="#5A4030",
                        corner_radius=0,
                        border_width=0
                    )
                    self.botao.place(x=inicio + i*70, y=4)
            balao.transient(self.janela)
            balao.attributes("-topmost", True)
            balao.lift()
            return balao



    def peao_promocao(self,peca_selecionada,n):
        self.peças[n//8][n%8] = peca_selecionada
        self.quadrados[n].configure(image=self.imagens[peca_selecionada])
        self.balao.destroy()      
        self.estados = True 
        self.fim_de_turno()
        return   



    def roque_seguro(self, linha, coluna, passo):
        original = self.peças
        rei = original[linha][coluna]
        cor = "brancas" if rei == "r" else "pretas"
        seguro = True

        for c in (coluna, coluna + passo, coluna + 2*passo):
            self.peças = [fileira.copy() for fileira in original]
            self.peças[linha][coluna] = "V"
            self.peças[linha][c] = rei
            if self.esta_em_xeque(cor):
                seguro = False
                break

        self.peças = original
        return seguro  

    def material_insuficiente(self):
        resto = [(self.peças[l][c].lower(), (l + c) % 2)
                 for l in range(8) for c in range(8)
                 if self.peças[l][c] not in ["V", "r", "R"]]

        if len(resto) == 1 and resto[0][0] == "c":
            return True
        return all(p == "b" for p, _ in resto) and len({cor for _, cor in resto}) <= 1
    
while jogo_xadrez().reiniciar:
    pass



# KinChess base finalizada: 
    # Dias programados 25/12/2026 - 26/12/2026
    # Tempo gasto: Em torno de 13 horas
    # Data finalizada 26/12/2026 aproximadamente



# KinChess regras finalizadas:
    # Dias programados: 26/12/2026 - 27/12/2026
    # Tempo Gasto: Em torno de 12 horas
    # Data finalizada - 27/12/2026



# KinChess mecânicas para adicionar:
    # TODO Estilizar o baner de turnos


