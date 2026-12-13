import DataLoader
import customtkinter as ctk
from PIL import Image, ImageTk


class InputDisplayCanvas(ctk.CTkCanvas):
    def __init__(self, master, dataLoader, width = 400, height = 300, highlightthickness = 1, **kwargs, ):
        super().__init__(master, width=width, height=height, highlightthickness = highlightthickness, **kwargs)

        self.configure(bg="Gray25")

        self.prevButtons = {} # dictionary of previous state of all controller inputs.
        self.prevAxis = {}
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

        self.UITriggers = {}
        for trigger, values in self.activeLayout.get("triggers").items():
            triggerSize = values.get("size", {})

            # self.triggerHeight = triggerSize[1]
            # self.triggerWidth = triggerSize[0]

            # self.pressedPil = Image.open(values.get("pressed", {})).resize((self.triggerWidth, self.triggerHeight))
            # self.unpressedPil = Image.open(values.get("unpressed", {})).resize((self.triggerWidth, self.triggerHeight))

            # self.pressedImg = ImageTk.PhotoImage(self.pressedPil)
            # self.unpressedImg = ImageTk.PhotoImage(self.unpressedPil)
            pressedImg = ImageTk.PhotoImage(Image.open(values.get("pressed", {}))
                                             .resize((triggerSize[0], triggerSize[1])))
            unpressedImg = ImageTk.PhotoImage(Image.open(values.get("unpressed", {}))
                                               .resize((triggerSize[0], triggerSize[1])))
            triggerX, triggerY = values.get("pos", {})
            triggerID = self.create_image(triggerX, triggerY, image = unpressedImg, anchor = "center")
            # self.fillID = self.create_image(triggerX, triggerY, image = pressedImg, anchor = "center")
            self.UITriggers[trigger] = [triggerID, unpressedImg, pressedImg]
   
    # UI feedback for buttons
    def updateButtonImage(self, button, isPressed):
        wasPressed = self.prevButtons.get(button, False)
        buttonId = self.UIButtons.get(button, [None])[0]

        if isPressed != wasPressed and button in self.UIButtons:  
            newImg = self.UIButtons[button][2] if isPressed else self.UIButtons[button][1]
            self.itemconfig(buttonId, image = newImg)

        self.prevButtons[button] = isPressed

    # UI Feedback for sticks
    def updateAxisImage(self, axisDict):
        if (axisDict["leftX"], axisDict["leftY"]) != (self.prevAxis.get("leftX", (0.0, 0.0)), self.prevAxis.get("leftY", (0.0, 0.0))):
            stickID = self.UISticks.get("left", [None])[0]
            if stickID is not None:
                stickCenter = self.activeLayout.get("sticks").get("left").get("center", {})
                maxOffset = self.activeLayout.get("sticks").get("left").get("MAX_OFFSET", {})
                x, y = stickCenter
                self.coords(
                    stickID, 
                    x + (axisDict["leftX"] * maxOffset),
                    y + (axisDict["leftY"] * maxOffset)
                )

        if (axisDict["rightX"], axisDict["rightY"]) != (self.prevAxis.get("rightX", (0.0, 0.0)), self.prevAxis.get("rightY", (0.0, 0.0))):
            stickID = self.UISticks.get("right", [None])[0]
            if stickID is not None:
                stickCenter = self.activeLayout.get("sticks").get("right").get("center", {})
                maxOffset = self.activeLayout.get("sticks").get("right").get("MAX_OFFSET", {})
                x, y = stickCenter
                self.coords(
                    stickID, 
                    x + (axisDict["rightX"] * maxOffset),
                    y + (axisDict["rightY"] * maxOffset)
                )

        if axisDict["lefttrigger"] != self.prevAxis.get("lefttrigger", 0.0):
            triggerID = self.UITriggers.get("left", [None])[0]
            # fillID = self.UITriggers.get("left", [None])[2]
            if triggerID is not None:
                
                # if axisDict["lefttrigger"] <= 0.01:
                #     self.itemconfig(fillID, state = "hidden")
                #     return

                # self.itemconfig(fillID, state = "normal")

                # cropHeight = int(self.triggerHeight * axisDict["lefttrigger"])
                # top = self.triggerHeight - cropHeight

                # croppedImg = self.pressedPil.crop((0, top, self.triggerWidth, self.triggerHeight))

                # newImg = ImageTk.PhotoImage(croppedImg)
                # self.itemconfig(self.fillID, image = newImg)
                # self.coords(self.fillID, 0, top)
                newImg = self.UITriggers["left"][2] if axisDict["lefttrigger"] > 0.0 else self.UITriggers["left"][1]
                self.itemconfig(triggerID, image = newImg)

        if axisDict["righttrigger"] != self.prevAxis.get("righttrigger", 0.0):
            triggerID = self.UITriggers.get("right", [None])[0]
            # fillID = self.UITriggers.get("right", [None])[2]
            if triggerID is not None:
                
                # if axisDict["righttrigger"] <= 0.01:
                #     self.itemconfig(self.fillID, state = "hidden")
                #     return
                
                # self.itemconfig(self.fillID, state = "normal")
                
                # cropHeight = int(self.triggerHeight * axisDict["righttrigger"])
                # top = self.triggerHeight - cropHeight
                
                # croppedImg = self.pressedPil.crop((0, top, self.triggerWidth, self.triggerHeight))
                
                # newImg = ImageTk.PhotoImage(croppedImg)
                # self.itemconfig(self.fillID, image = newImg)
                # self.coords(self.fillID, 0, top)
                newImg = self.UITriggers["right"][2] if axisDict["righttrigger"] > 0.0 else self.UITriggers["right"][1]
                self.itemconfig(triggerID, image = newImg)

        self.prevAxis = axisDict



        # for stickName, values in self.activeLayout.get("sticks").items():
        #     if "
            
    # def updateAxisImage(self, leftX, leftY):
    #     if (leftX, leftY) != self.prevAxis:
    #         x, y = self.stickCenter
    #         self.canvas.coords(
    #             self.stickId, 
    #             x + (leftX * self.MAX_OFFSET),
    #             y + (leftY * self.MAX_OFFSET)
    #         )
    #         self.prevAxis = (leftX, leftY)