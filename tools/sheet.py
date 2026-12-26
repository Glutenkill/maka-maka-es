from PIL import Image
def sheet(paths,out,cols=4):
    ims=[Image.open(p).resize((256,224)) for p in paths]
    rows=(len(ims)+cols-1)//cols; S=Image.new('RGB',(cols*260,rows*228))
    for i,im in enumerate(ims): S.paste(im,((i%cols)*260,(i//cols)*228))
    S.save(out)
