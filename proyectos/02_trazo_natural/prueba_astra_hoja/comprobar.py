"""Pruebas independientes. Desde aquí: python -B -X utf8 comprobar.py
Se leen los videos locales y los datos de la prueba. No modifica los resultados.
"""
from generar import (AQUI, CARTA, SERVILLETA, W, H, camara, leer, movimiento,
                     secuencia, np, json, sp)


from scipy.ndimage import binary_fill_holes


def interior(im, fila):
    # [DECISIÓN DE DISEÑO] Excluir los cuadernos y las rayas claras del piso.
    # Si se abre el borde, el blanco de la hoja se comunica con el exterior.
    x,y=map(int,fila[9:11])
    recorte=im.crop((max(535,x-261),max(0,y-216),x+261,min(H,y+216)))
    mascara=np.asarray(recorte)<105
    return int(binary_fill_holes(mascara).sum()-mascara.sum())


def medir(datos, parametros):
    serie = movimiento(datos,*parametros)
    estado = np.asarray([m for m,_ in serie])
    # En vez de otra curva de control se mide la superficie realmente dibujada.
    centro = camara(datos,estado)[:,:,:,:2].mean((1,2))
    alto = estado[:,:,:,1]
    apoyos = np.where(alto.min((1,2))==0.)[0]
    toque = int(apoyos[0])
    if len(apoyos)!=len(serie)-toque or alto.min()<0:
        raise ValueError("FALLIDA · El apoyo se pierde o atraviesa el suelo.")
    estiramiento = []
    for eje,medida in [(2,parametros[0][0]),(1,parametros[0][1])]:
        longitudes = np.linalg.norm(np.diff(estado,axis=eje),axis=3)
        estiramiento.append((longitudes/(medida/(estado.shape[eje]-1))-1.).ravel())
    diferencias = np.abs(np.concatenate(estiramiento))*100
    signo = np.sign(np.diff(centro[:toque,0]))
    extremos = np.where(signo[1:]*signo[:-1]<0)[0]+1
    return dict(tamano_mm=parametros[0],masa_g=parametros[1],rigidez=parametros[2],
                primer_apoyo=toque,apoyo_continuo="APROBADA",
                fraccion_en_suelo_final=float(np.mean(alto[-1]==0.)),
                recorrido_horizontal_px=float(np.ptp(centro[:,0])),
                cambios_de_sentido=extremos.tolist(),
                avance_tras_roce_px=float(centro[-1,0]-centro[toque,0]),
                max_desviacion_longitud_local_pct=float(diferencias.max()),
                media_desviacion_longitud_local_pct=float(diferencias.mean())),centro


def clips():
    estado = {}
    for etiqueta in ["v1","v2","v3","final","servilleta"]:
        ruta = AQUI / ("hoja_final.mp4" if etiqueta=="final" else etiqueta+".mp4")
        tabla = np.loadtxt(AQUI/(etiqueta+".csv"),delimiter=",",skiprows=1)
        cmd = ["ffprobe","-v","error","-show_entries",
               "stream=codec_name,width,height,avg_frame_rate,nb_frames,duration,pix_fmt","-of","json",str(ruta)]
        canales = json.loads(sp.check_output(cmd))["streams"]
        assert len(canales)==1
        m = canales[0]
        assert (m["width"],m["height"],m["avg_frame_rate"])==(W,H,"24/1")
        assert 4<=float(m["duration"])<=7
        assert tabla[:,11].min()>12 and tabla[:,12].min()>=0
        assert tabla[-1,13]>0 and tabla[0,13]==0
        areas=[]
        cola=0
        previa=None
        for k,im in enumerate(secuencia(ruta,24)):
            areas.append(interior(im,tabla[k]))
            raw=im.tobytes()
            cola=cola+1 if raw==previa else 1
            previa=raw
        assert k+1==int(m["nb_frames"])==len(tabla) and cola>=12
        # [DECISIÓN DE DISEÑO] Un área de 2000 px evita confundir la ramita
        # con el contorno. Es un aviso para revisar, no un juicio estético.
        avisos=[k for k,area in enumerate(areas) if area<2000]
        estado[etiqueta]=dict(video="APROBADA",formato=m,
                              interior="FALLIDA" if avisos else "APROBADA",
                              minimo_interior_px=min(areas),revisar_cuadros=avisos,
                              cuadros_finales_identicos=cola,
                              margen_px=float(tabla[:,11].min()),
                              primer_contacto=int(np.nonzero(tabla[:,13])[0][0]))
    return estado


def pruebas():
    datos=leer(AQUI/"movimiento.json")
    resultados=clips()
    variaciones={}
    for nombre,material in [("final",CARTA), ("servilleta",SERVILLETA),
                            ("solo_tamano",(SERVILLETA[0],CARTA[1],CARTA[2])),
                            ("solo_masa",(CARTA[0],SERVILLETA[1],CARTA[2])),
                            ("solo_rigidez",(CARTA[0],CARTA[1],SERVILLETA[2]))]:
        valores,centro=medir(datos,material)
        variaciones[nombre]=valores
        if nombre in resultados:
            tabla=np.loadtxt(AQUI/(nombre+".csv"),delimiter=",",skiprows=1)
            assert np.allclose(centro,tabla[:len(centro),9:11],atol=1.e-5,rtol=0.)
            assert valores["primer_apoyo"]==resultados[nombre]["primer_contacto"]
        if nombre=="final":
            original=centro
        else:
            n=min(len(centro),len(original))
            cambio=float(np.linalg.norm(centro[:n]-original[:n],axis=1).max())
            assert cambio>1.
            valores["mayor_cambio_centro_px"]=cambio
    return {"videos":resultados,"reutilizacion":"APROBADA","variaciones":variaciones}


if __name__=="__main__":
    print(json.dumps(pruebas(),ensure_ascii=False,indent=2))
