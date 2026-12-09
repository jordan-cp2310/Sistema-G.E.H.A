"""Adaptador estructural entre el contrato de GEHA y la biblioteca ReportLab."""
import os
import tempfile
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape

from src.servicios.contratos import ExportadorHorario


class ExportadorReportLab(ExportadorHorario):
    def exportar(self, ruta, horario, sesiones, filtros, configuracion):
        try:
            import reportlab
            from reportlab.lib import colors
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.ttfonts import TTFont
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.lib.pagesizes import A4, landscape
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, LongTable, TableStyle
        except ImportError as error:
            raise ValueError("Instala la dependencia de PDF con: py -m pip install -r requirements.txt") from error

        # ReportLab distribuye DejaVu/Bitstream Vera con el paquete. Se incrusta
        # para que el PDF se lea igual en visores sin Helvetica instalada.
        fuentes = Path(reportlab.__file__).parent / "fonts"
        pdfmetrics.registerFont(TTFont("GEHA Sans", str(fuentes / "Vera.ttf")))
        pdfmetrics.registerFont(TTFont("GEHA Sans Bold", str(fuentes / "VeraBd.ttf")))
        destino = Path(ruta)
        temporal = None
        try:
            with tempfile.NamedTemporaryFile(dir=destino.parent, suffix=".pdf", delete=False) as archivo:
                temporal = Path(archivo.name)
            doc = SimpleDocTemplate(str(temporal), pagesize=landscape(A4), leftMargin=36,
                                    rightMargin=36, topMargin=34, bottomMargin=38, title=horario["nombre"])
            estilos = getSampleStyleSheet()
            for nombre in ("Normal", "BodyText"):
                estilos[nombre].fontName = "GEHA Sans"
            for nombre in ("Heading3", "Title"):
                estilos[nombre].fontName = "GEHA Sans Bold"
            estilos["BodyText"].fontSize = 9
            estilos["BodyText"].leading = 11
            marca = configuracion.get("institucion", "G.E.H.A. · Horarios académicos")
            campus = configuracion.get("campus", "")
            contenido = [
                Paragraph(escape(marca), estilos["Heading3"]),
                Paragraph(escape(horario["nombre"]), estilos["Title"]),
                Paragraph(escape(f"{horario['periodo']} · {horario['codigo']} · Versión {horario['version']} · "
                                 f"{horario['estado'].upper()}"), estilos["Normal"]),
            ]
            if campus:
                contenido.append(Paragraph(escape("Campus " + campus), estilos["Normal"]))
            if horario["fecha_aprobacion"]:
                fecha = datetime.fromisoformat(horario["fecha_aprobacion"]).astimezone()
                contenido.append(Paragraph(escape(f"Aprobación interna · {fecha:%d/%m/%Y %H:%M %Z}"),
                                           estilos["Normal"]))
            detalle = " · ".join(f"{campo.capitalize()} = {valor}" for campo, valor in filtros.items() if valor)
            if detalle:
                contenido.append(Paragraph(escape(detalle), estilos["Normal"]))
            contenido.append(Spacer(1, 12))
            encabezado = ("Día", "Hora", "Paralelo", "Asignatura", "Docente", "Espacio", "Tipo")
            filas = [encabezado]
            tipos = {"teoria": "Teoría", "practica": "Práctica", "tutoria": "Tutoría"}
            for fila in sesiones:
                datos = (fila["dia"], f"{fila['inicio']}–{fila['fin']}",
                         f"{fila['carrera']} / {fila['paralelo']}", fila["materia_nombre"],
                         fila["profesor_nombre"], f"{fila['aula']} · {fila['aula_nombre']}", tipos[fila["tipo"]])
                filas.append([Paragraph(escape(str(valor)), estilos["BodyText"]) for valor in datos])
            tabla = LongTable(filas, colWidths=(70, 76, 80, 168, 135, 138, 83), repeatRows=1)
            tabla.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#173452")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "GEHA Sans Bold"),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#eef3f7")]),
                ("LINEBELOW", (0, -1), (-1, -1), 0.5, colors.HexColor("#aebfcf")),
            ]))
            contenido.append(tabla)
            doc.build(contenido, onFirstPage=self._pie, onLaterPages=self._pie)
            os.replace(temporal, destino)
        except OSError as error:
            raise ValueError("No se pudo guardar el PDF. Revisa la carpeta y si el archivo está abierto.") from error
        finally:
            if temporal is not None:
                temporal.unlink(missing_ok=True)

    @staticmethod
    def _pie(canvas, doc):
        canvas.setFont("GEHA Sans", 8)
        canvas.drawString(36, 24, "G.E.H.A.  |  Resumen semanal")
        canvas.drawRightString(doc.pagesize[0] - 36, 24, f"Página {doc.page}")
