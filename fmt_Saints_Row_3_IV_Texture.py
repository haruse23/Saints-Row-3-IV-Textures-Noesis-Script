from inc_noesis import *

def registerNoesisTypes():    
    handle = noesis.register("Saints Row 3/IV Texture", ".cpeg_pc")
    noesis.setHandlerTypeCheck(handle, CheckType)
    noesis.setHandlerLoadRGBA(handle, LoadTexture)
    return 1

def CheckType(data):
    return 1 

def readCString(bs):
    chars = []
    while True:
        b = bs.readUByte()
        if b == 0:
            break
        chars.append(b)
    return bytes(chars).decode("ascii", errors="replace")

def decodeR5G6B5(data, width, height):
    import struct
    rgba = bytearray(width * height * 4)
    for i in range(width * height):
        pixel = struct.unpack_from("<H", data, i * 2)[0]
        r = ((pixel >> 11) & 0x1F) << 3
        g = ((pixel >> 5) & 0x3F) << 2
        b = (pixel & 0x1F) << 3
        a = 255
        rgba[i*4:i*4+4] = bytes([r, g, b, a])
    return rgba

def decodeA1R5G5B5(data, width, height):
    import struct
    rgba = bytearray(width * height * 4)
    for i in range(width * height):
        pixel = struct.unpack_from("<H", data, i*2)[0]
        a = 255 if (pixel & 0x8000) else 0
        r = ((pixel >> 10) & 0x1F) << 3
        g = ((pixel >> 5) & 0x1F) << 3
        b = (pixel & 0x1F) << 3
        rgba[i*4:i*4+4] = bytes([r, g, b, a])
    return rgba

def decodeA4R4G4B4(data, width, height):
    import struct
    rgba = bytearray(width * height * 4)
    for i in range(width * height):
        pixel = struct.unpack_from("<H", data, i*2)[0]
        a = ((pixel >> 12) & 0xF) * 17
        r = ((pixel >> 8) & 0xF) * 17
        g = ((pixel >> 4) & 0xF) * 17
        b = (pixel & 0xF) * 17
        rgba[i*4:i*4+4] = bytes([r, g, b, a])
    return rgba

def decodeR8G8B8(data, width, height):
    rgba = bytearray(width * height * 4)
    for i in range(width * height):
        r = data[i*3]
        g = data[i*3 + 1]
        b = data[i*3 + 2]
        a = 255
        rgba[i*4:i*4+4] = bytes([r, g, b, a])
    return rgba

def decodeA8R8G8B8(data, width, height):
    rgba = bytearray(width * height * 4)
    for i in range(width * height):
        a = data[i*4]
        r = data[i*4 + 1]
        g = data[i*4 + 2]
        b = data[i*4 + 3]
        rgba[i*4:i*4+4] = bytes([r, g, b, a])
    return rgba

def decodeV8U8(data, width, height):
    import struct
    rgba = bytearray(width * height * 4)
    for i in range(width * height):
        v = struct.unpack_from("b", data, i*2)[0]  # signed byte
        u = struct.unpack_from("b", data, i*2 + 1)[0]  # signed byte
        
        # Map from [-128,127] to [0,255]
        r = (u + 128)
        g = (v + 128)
        b = 128  # neutral blue
        a = 255
        
        rgba[i*4:i*4+4] = bytes([r, g, b, a])
    return rgba

def decodeCxV8U8(data, width, height):
    import struct
    rgba = bytearray(width * height * 4)
    for i in range(width * height):
        # Skip first byte (C)
        v = struct.unpack_from("b", data, i*2 + 1)[0]
        
        r = 128  # constant or zero
        g = (v + 128)
        b = 128
        a = 255
        
        rgba[i*4:i*4+4] = bytes([r, g, b, a])
    return rgba

def decodeA8(data, width, height):
    rgba = bytearray(width * height * 4)
    for i in range(width * height):
        a = data[i]
        rgba[i*4:i*4+4] = bytes([255, 255, 255, a])
    return rgba







def LoadTexture(data, texList):
    bs = NoeBitStream(data)

    Magic = bs.readBytes(4) # Always GEKV

    bs.seek(4, 1)

    Size_Of_cpeg_pc = bs.readUInt() # Metadata file

    Size_Of_gpeg_pc = bs.readUInt() # Pixel data file

    Number_Of_Textures = bs.readUInt()

    bs.seek(4, 1)

    # Header finished

    # === Find the matching .gpeg_pc file ===
    cpeg_name = rapi.getInputName()
    base_name = cpeg_name.replace(".cpeg_pc", "")
    gpeg_name = base_name + ".gpeg_pc"

    if not os.path.exists(gpeg_name):
        print("ERROR: Companion gpeg_pc file not found:", gpeg_name)
        return 0
    
    # === Load pixel data ===
    Pixel_Data = rapi.loadIntoByteArray(gpeg_name)
    
    Textures_Offsets = []
    Textures_Widths = []
    Textures_Heights = []
    Textures_Types = []
    Textures_Mipmap_Counts = []
    Textures_Sizes = []
    for i in range(Number_Of_Textures): # Read each Texture Metadata
        Texture_Offset = bs.readUInt() # Texture Data offset (start) in gpeg_pc
        Textures_Offsets.append(Texture_Offset)

        bs.seek(4, 1)

        Width = bs.readUShort()
        Textures_Widths.append(Width)

        Height = bs.readUShort()
        Textures_Heights.append(Height)

        Texture_Type = bs.readUInt()
        Textures_Types.append(Texture_Type)

        bs.seek(19, 1)

        Mipmap_Count = bs.readBytes(1)
        Textures_Mipmap_Counts.append(Mipmap_Count)

        Texture_Size = bs.readUInt() # Size of texture data
        Textures_Sizes.append(Texture_Size)

        bs.seek(32, 1)

    Texture_Names = []
    print(bs.tell())
    for i in range(Number_Of_Textures): # Read each Texture Name
        Texture_Name = readCString(bs)
        Texture_Names.append(Texture_Name)


    for i in range(Number_Of_Textures): # Load and View each Texture Data
        Texture_Name = Texture_Names[i]
        Width = Textures_Widths[i]
        Height = Textures_Heights[i]
        Texture_Type = Textures_Types[i]

        Texture_Offset = Textures_Offsets[i]
        Texture_Size = Textures_Sizes[i]
        Texture_Data = Pixel_Data[Texture_Offset : Texture_Offset + Texture_Size]


        if Texture_Type == 400:
            tex = NoeTexture(Texture_Name, Width, Height, Texture_Data, noesis.NOESISTEX_DXT1)
            texList.append(tex)

        elif Texture_Type == 401:
            tex = NoeTexture(Texture_Name, Width, Height, Texture_Data, noesis.NOESISTEX_DXT3)
            texList.append(tex)

        elif Texture_Type == 402 or Texture_Type == 701:
            tex = NoeTexture(Texture_Name, Width, Height, Texture_Data, noesis.NOESISTEX_DXT5)
            texList.append(tex)
        
        elif Texture_Type == 403:
            rgba = decodeR5G6B5(Texture_Data, Width, Height)
            tex = NoeTexture(Texture_Name, Width, Height, rgba, noesis.NOESISTEX_RGBA32)
            texList.append(tex)
        
        elif Texture_Type == 404:
            rgba = decodeA1R5G5B5(Texture_Data, Width, Height)
            tex = NoeTexture(Texture_Name, Width, Height, rgba, noesis.NOESISTEX_RGBA32)
            texList.append(tex)
        
        elif Texture_Type == 405:
            rgba = decodeA4R4G4B4(Texture_Data, Width, Height)
            tex = NoeTexture(Texture_Name, Width, Height, rgba, noesis.NOESISTEX_RGBA32)
            texList.append(tex)
        
        elif Texture_Type == 406:
            rgba = decodeR8G8B8(Texture_Data, Width, Height)
            tex = NoeTexture(Texture_Name, Width, Height, rgba, noesis.NOESISTEX_RGBA32)
            texList.append(tex)

        elif Texture_Type == 407:
            rgba = decodeA8R8G8B8(Texture_Data, Width, Height)
            tex = NoeTexture(Texture_Name, Width, Height, rgba, noesis.NOESISTEX_RGBA32)
            texList.append(tex)

        elif Texture_Type == 408:
            rgba = decodeV8U8(Texture_Data, Width, Height)
            tex = NoeTexture(Texture_Name, Width, Height, rgba, noesis.NOESISTEX_RGBA32)
            texList.append(tex)

        elif Texture_Type == 409:
            rgba = decodeCxV8U8(Texture_Data, Width, Height)
            tex = NoeTexture(Texture_Name, Width, Height, rgba, noesis.NOESISTEX_RGBA32)
            texList.append(tex)

        elif Texture_Type == 410:
            rgba = decodeA8(Texture_Data, Width, Height)
            tex = NoeTexture(Texture_Name, Width, Height, rgba, noesis.NOESISTEX_RGBA32)
            texList.append(tex)

        else:
            print("Unsupported Texture Type: {}".format(Texture_Type))


    return 1