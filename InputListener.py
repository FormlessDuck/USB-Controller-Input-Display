import sdl2
import ctypes
from widgets import InputDisplayCanvas



class InputHandler:
    def __init__(self):
        sdl2.SDL_SetHint(sdl2.SDL_HINT_JOYSTICK_THREAD, b"1")
        sdl2.SDL_SetHint(sdl2.SDL_HINT_JOYSTICK_ALLOW_BACKGROUND_EVENTS, b"1")
        
        if sdl2.SDL_Init(sdl2.SDL_INIT_GAMECONTROLLER | sdl2.SDL_INIT_JOYSTICK) != 0:
            error = sdl2.SDL_GetError().decode("utf-8")
            raise RuntimeError(f"SDL_Init failed: {error}")
        
        self.standardController = None # For use with standard controllers, i.e, XBox, Playstation, Switch
        self.genericController = None #For use with generic gamepads that use raw usb data
        self.activeDevice = None # Id of connected controller
        self.reconnect_after_id = None
        
        self.axis_enums = {
                "leftX": sdl2.SDL_CONTROLLER_AXIS_LEFTX,
                "leftY": sdl2.SDL_CONTROLLER_AXIS_LEFTY,
                "rightX": sdl2.SDL_CONTROLLER_AXIS_RIGHTX,
                "rightY": sdl2.SDL_CONTROLLER_AXIS_RIGHTY,
                "lefttrigger":  sdl2.SDL_CONTROLLER_AXIS_TRIGGERLEFT,
                "righttrigger": sdl2.SDL_CONTROLLER_AXIS_TRIGGERRIGHT
        }
        
        # self.connectController()
        # self.updateLoop()

        # New
        # self.startInputListen(None)
        
        # IMPORTANT ------- Listen loop DOES NOT START
        
    def startInputListen(self, window):
        # Context is the Canvas, Window, or CTk class that is currently controlling input listening.
        # It should have methods such as 'handleButtonInput()' & 'handleControllerConnected()'
        # This way, different windows can take control and handle input differently depending on it's own needs. (button highlight on press vs. creating a new mapping)
        
        # This would make use of 'Interfaces' (each class has the same methods 'handleButtonInput', etc) & 'Injection' (relevant class is passed in at start and become the target of method calls, property updates, etc.)
        
        self.window = window
        print("InputListener start")
        self.connectController()
        self.updateLoop()
        
        
    def connectController(self, close_current=True):
        if close_current:
            self.closeActive(self.window)
        
        # TODO remove label reference and call method of injected class (self.window)
        # This 

        for i in range(sdl2.SDL_NumJoysticks()):
            if sdl2.SDL_IsGameController(i):
                self.standardController = sdl2.SDL_GameControllerOpen(i)
                gamepad = sdl2.SDL_GameControllerGetJoystick(self.standardController)
                self.activeDevice = sdl2.SDL_JoystickInstanceID(gamepad)
                name = sdl2.SDL_GameControllerName(self.standardController).decode("utf-8", errors = "ignore")
                
                # New self.window method
                self.window.handleControllerConnect("standard", name, self.standardController )
                
                return
            else:
                self.genericController = sdl2.SDL_JoystickOpen(i)
                self.activeDevice = sdl2.SDL_JoystickInstanceID(self.genericController)
                name = sdl2.SDL_JoystickName(self.genericController).decode("utf-8", errors = "ignore")
                
                # New self.window method
                self.window.handleControllerConnect("generic", name, self.genericController )
                
                return
            
    def closeActive(self, window): 
        # TODO actually close it
        if self.standardController:
            sdl2.SDL_GameControllerClose(self.standardController)
            self.standardController = None
        if self.genericController:
            sdl2.SDL_JoystickClose(self.genericController)
            self.genericController = None
        self.activeDevice = None
        
        self.window.handleCloseActiveControllers() # New 
        # self.prevButtons.clear()    

    def reconnectController(self):
        self.reconnect_after_id = None
        if self.activeDevice is None:
            self.connectController(close_current=False)

    def scheduleControllerReconnect(self):
        if self.reconnect_after_id is None:
            self.reconnect_after_id = self.window.after(100, self.reconnectController)
        
    def updateLoop(self): # Input polling loop
        
        # print("in loop")
        event = sdl2.SDL_Event()
        while sdl2.SDL_PollEvent(ctypes.byref(event)) != 0:
            if event.type == sdl2.SDL_JOYDEVICEADDED and self.activeDevice is None:
                print("devadd")
                self.scheduleControllerReconnect()
            elif event.type == sdl2.SDL_JOYDEVICEREMOVED and event.jdevice.which == self.activeDevice:
                print("devremoved")
                self.closeActive(self.window)
                self.scheduleControllerReconnect()
                
            # Fix for multiple mapping assignments of the same button
            # Also requires some changes for inputDisplayCanvas hupdateButtonImage & ALL handleButtonInput() new param: isReleased    
            # elif event.type == sdl2.SDL_CONTROLLERBUTTONDOWN:
            #     print("down")
            #     button_id = event.cbutton.button
            #     self.window.handleButtonInput(True, False, rawName = sdl2.SDL_GameControllerGetStringForButton(button_id).decode("utf-8").upper())    
            elif event.type == sdl2.SDL_CONTROLLERBUTTONUP:
                button_id = event.cbutton.button
                self.window.handleButtonInput(False, True, rawName = sdl2.SDL_GameControllerGetStringForButton(button_id).decode("utf-8").upper())

        if self.standardController:
            
            axis_values = {}

            for label, axis in self.axis_enums.items():
                axis_values[label] = sdl2.SDL_GameControllerGetAxis(self.standardController, axis) / 32767.0

            # grab normalized analog axis positions
            # leftX = sdl2.SDL_GameControllerGetAxis(self.standardController, sdl2.SDL_CONTROLLER_AXIS_LEFTX) / 32767.0
            # leftY = sdl2.SDL_GameControllerGetAxis(self.standardController, sdl2.SDL_CONTROLLER_AXIS_LEFTY) / 32767.0
            # leftTrigger = sdl2.SDL_GameControllerGetAxis(self.standardController, sdl2.SDL_CONTROLLER_AXIS_TRIGGERLEFT) / 32767.0
            # rightTrigger = sdl2.SDL_GameControllerGetAxis(self.standardController, sdl2.SDL_CONTROLLER_AXIS_TRIGGERRIGHT) / 32767.0

            # self.updateAxisImage(leftX, leftY)
            self.window.handleAxisInput(axis_values)
            
            for button in range(sdl2.SDL_CONTROLLER_BUTTON_MAX):
                isPressed = bool(sdl2.SDL_GameControllerGetButton(self.standardController, button))
                
                # This should be handled differently since it depends on the profile.inputMap. This raw "GetStringForButton" should be passed and handled by the self.window
                # buttonName = self.n64Map.get(sdl2.SDL_GameControllerGetStringForButton(button).decode("utf-8").upper())
                # self.updateButtonImage(buttonName, isPressed)
                
                self.window.handleButtonInput(isPressed, False, rawName = sdl2.SDL_GameControllerGetStringForButton(button).decode("utf-8").upper())
                
            # This block handles N64 controllers specifically, as the Z trigger reads as axis 4, rather than a button. This code reads the axis, and adds the button to the button dict.
            # some usb adapters poll at lower rates, so a held button, especially one that reads as an analog axis, will dip low for a frame when held. I updated this block to account for that 
            # so the button doesnt refire every frame unless i want it to. 

            # joy = sdl2.SDL_GameControllerGetJoystick(self.standardController)
            # if sdl2.SDL_JoystickNumAxes(joy) > 4:
            #     axisVal = sdl2.SDL_JoystickGetAxis(joy, 4)

            #     zPressed = self.handleTriggerAsButton(axisVal) # Using method
                
            #     self.window.handleButtonInput(zPressed, rawName = "Z", mappedName = "Z")
                

        # elif self.genericController:
        #     numButtons = sdl2.SDL_JoystickNumButtons(self.genericController)

        #     if sdl2.SDL_JoystickNumAxes(self.genericController) >= 2:
        #         # leftX = sdl2.SDL_JoystickGetAxis(self.genericController, 0) /32767.0
        #         # leftY = sdl2.SDL_JoystickGetAxis(self.genericController, 1) / 32767.0
        #         for label, axis in self.axis_enums.items():
        #             axis_values[label] = sdl2.SDL_GameControllerGetAxis(self.genericController, axis) / 32767.0

        #     for button in range(numButtons):
        #         isPressed = bool(sdl2.SDL_GameControllerGetButton(self.standardController, button)) # WONT WORK - needs to be Joystick function with self.genericController
        #         buttonName = self.n64Map.get(sdl2.SDL_GameControllerGetStringForButton(button).decode("utf-8").upper())
        #         # self.updateButtonImage(buttonName, isPressed)
        #         self.window.handleButtonInput(isPressed, mappedName = buttonName)

        #     # This wont work for generic since it attempts to get Joystick reference from a SDtandard controller
        #     # joy = sdl2.SDL_GameControllerGetJoystick(self.standardController)
        #     # if sdl2.SDL_JoystickNumAxes(joy) > 4:
        #     if sdl2.SDL_JoystickNumAxes(self.genericController) > 4: # This corresponds to AXIS 4 which is LEFTTRIGGER. it will be present in `axis_values` as `lefttrigger`. However, in the dict, it has already been normalized
        #         axisVal = sdl2.SDL_JoystickGetAxis(joy, 4) # Z axis (as button)
                
        #         # zPressed = self.handleTriggerAsButton(axisVal) # Using method
            
        #         # if axisVal > 16000:
        #         #     self.zLow = 0
        #         #     zPressed = True
        #         # elif axisVal < 8000:
        #         #     self.zLow = getattr(self, "zLow", 0) + 1
        #         #     zPressed = self.prevButtons.get("Z", False) if self.zLow < 2 else False
        #         # else:
        #         #     zPressed = self.prevButtons.get("Z", False)
            
        #         buttonName = self.n64Map.get("Z", "Z")
        #         # self.updateButtonImage(buttonName, zPressed)
        #         self.window.handleButtonInput(False, rawName = "lefttrigger", mappedName = "Z")
        
        # waits for 16 ms before calling the loop again. results in approx. 60 fps update time
        # Moved to being handled by the calling class        
        # self.after(16, self.updateLoop)
        self.window.updateInputFrame()        
        
    # This will eventually depend on the map and should happen 'in-self.window'
    # In other words, the calling class (self.window) should take the axis input and parse it according to the profile.inputMap and not here, same as buttons
    # def handleTriggerAsButton(self, axisVal) -> bool:
    #     prevZ = False
    
    #     if axisVal > 16000:
    #         self.zLow = 0
    #         zPressed = True
    #     elif axisVal < 8000:
    #         self.zLow = getattr(self, "zLow", 0) + 1
    #         zPressed = prevZ if self.zLow < 2 else False
    #     else:
    #         zPressed = prevZ
            
    #     return zPressed
    
    def getControllerGUUID(self, controller):
        guuid = "Undetected"
        joy = None
        
        if isinstance(controller, ctypes.POINTER(sdl2.SDL_GameController)):
            joy = sdl2.SDL_GameControllerGetJoystick(controller)
        elif isinstance(controller, ctypes.POINTER(sdl2.SDL_Joystick)):
            joy = controller

        guid = sdl2.SDL_JoystickGetGUID(joy)
        guid_buf = ctypes.create_string_buffer(33)
        sdl2.SDL_JoystickGetGUIDString(guid, guid_buf, 33)
        guid_str = guid_buf.value.decode("utf-8")

        guuid = guid_str
            
        return guuid
    
    # only works for standard i think
    def getControllerInputs(self, standardController):
        available = []
        for btn in range(sdl2.SDL_CONTROLLER_BUTTON_MAX):
            if sdl2.SDL_GameControllerHasButton(standardController, btn):
                name = sdl2.SDL_GameControllerGetStringForButton(btn).decode("utf-8")
                available.append(name.upper())
        return available