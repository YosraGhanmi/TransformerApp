
from pdfrw import PdfReader, PdfWriter, PdfDict ,PdfName, PdfObject
 
def remplir_formulaire(input_pdf, output_pdf, champs):
    pdf = PdfReader(input_pdf)
        # 👇 Forcer le rendu des champs
    if pdf.Root:
        pdf.Root.AcroForm.update(
            PdfDict(NeedAppearances=PdfObject('true'))
        )
 
    for page in pdf.pages:
        annotations = page['/Annots']
        if annotations:
            for annot in annotations:
                if annot['/Subtype'] == '/Widget' and annot['/T']:
                    nom_champ = annot['/T'][1:-1]  # Enlève les parenthèses autour du nom
                    if nom_champ in champs:
                        annot.update(PdfDict(V=str(champs[nom_champ])))
                        annot.update(PdfDict(AP=''))  # Force l'affichage
 
    PdfWriter(output_pdf, trailer=pdf).write()
 
# === Chemins des fichiers ===
input_pdf = "output/100_kva_form.pdf"
output_pdf = "./formulaire_rempli.pdf"
 
# === Valeur à insérer ===
champs_pdf = {
    "kVA": "100 kVA"
}
 
# === Appel de la fonction ===
remplir_formulaire(input_pdf, output_pdf, champs_pdf)

 


 
