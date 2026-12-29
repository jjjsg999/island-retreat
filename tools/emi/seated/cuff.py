# cuff.py: where the middle of her sleeve is at some heights, on her own measure (sg: 1 her left, -1 her right). split.py uses it to tell the sleeves from the shirt.
import numpy as np
AX=lambda y,sg: (np.interp(y,[-.33,-.30,-.25,-.20,-.15],[.2355,.2330,.2265,.2145,.2075])*sg, np.interp(y,[-.33,-.30,-.25,-.15],[-.0985,-.1005,-.1025,-.106]))
