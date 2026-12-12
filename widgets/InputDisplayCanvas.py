import DataLoader
import customtkinter as ctk
from PIL import Image, ImageTk


class InputDisplayCanvas(ctk.CTkCanvas):
    def __init__(self, master, dataLoader, width = 400, height = 300, **kwargs, ):
        super().__init__(master, width=width, height=height, **kwargs)

        self.configure(bg="Gray25")

        self.prevButtons = {} # dictionary of previous state of all controller inputs.
        self.dataLoader = dataLoader
        

        # Moved outside of the canvas so it doesnt mess with the button layout. It is at the bottom of the Window now.
        # self.statusLabel = ctk.CTkLabel(self, text="Looking for Controller...")
        # self.statusLabel.pack(pady=10)
        
    def handleControllerConnect(self, type, name, controller):
        # self.statusLabel.configure(text = f"Connected ({type}): {name}")
        # Do the thing here like labels, etc
        pass
    
    def handleCloseActiveControllers(self):
        print("Close Active - NA")
    
    # ----------- UI Methods
        
    # Draw selected InputMap
    def drawUIMap(self, mapLabel = "N64"): # Gotten from profile.layout
        
        if self.dataLoader.layouts is None:
            print("Create UI Layout: Error reading map data")
            return
        
        if mapLabel not in self.dataLoader.layouts:
            print(f"Create UI Layout: Error drawing selected map -> {mapLabel}" )

        self.UIButtons = {}
        self.activeLayout = self.dataLoader.layouts.get(mapLabel)
        uiMap = self.activeLayout.get("buttons")  # will never throw because of the check above. If mapLabel is not in self.layouts, we have a bigger problem.
        
        # for button, values in self.n64Buttons.items():
        for button, values in uiMap.items():
            buttonSize = values.get("size", {})
            pressedImg = ImageTk.PhotoImage(Image.open(values.get("pressed", {}))
                                            .resize((buttonSize[0], buttonSize[1]))) 
            unpressedImg = ImageTk.PhotoImage(Image.open(values.get("unpressed", {}))
                                              .resize((buttonSize[0], buttonSize[1])))
            buttonX, buttonY = values.get("pos", {})
            buttonID = self.create_image(buttonX, buttonY, image = unpressedImg, anchor = "center")
            self.UIButtons[button] = [buttonID, unpressedImg, pressedImg]

        # Just left this and can mess with it later
        self.UISticks = {}
        for stick, values in self.activeLayout.get("sticks").items():
            stickSize = values.get("size", {})
            stickImg = ImageTk.PhotoImage(Image.open(values.get("image", {}))
                                          .resize((stickSize[0], stickSize[1])))
            stickX, stickY = values.get("center", {})
            stickID = self.create_image(stickX, stickY, image = stickImg, anchor = "center")
            self.UISticks[stick] = [stickID, stickImg]
            
            
    # UI feedback for buttons
    def updateButtonImage(self, button, isPressed):
        wasPressed = self.prevButtons.get(button, False)
        buttonId = self.UIButtons.get(button, [None])[0]

        if isPressed != wasPressed and button in self.UIButtons:  
            newImg = self.UIButtons[button][2] if isPressed else self.UIButtons[button][1]
            self.itemconfig(buttonId, image = newImg)

        self.prevButtons[button] = isPressed

    # UI Feedback for sticks
    def updateStickImage(self, axisArr, a):
        
        pass

        # for stickName, values in self.activeLayout.get("sticks").items():
        #     if "
            
    # def updateStickImage(self, leftX, leftY):
    #     if (leftX, leftY) != self.prevStick:
    #         x, y = self.stickCenter
    #         self.canvas.coords(
    #             self.stickId, 
    #             x + (leftX * self.MAX_OFFSET),
    #             y + (leftY * self.MAX_OFFSET)
    #         )
    #         self.prevStick = (leftX, leftY)