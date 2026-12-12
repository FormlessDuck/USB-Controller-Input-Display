# USB-Controller-Input-Display
---












---
## Profile.py

_Draft Setup_

Relevant files:
- Profile.py (Main CTK App/Window)
- DataLoader.py (Json Load/Save)
- InputListener.py (SDL2 Input listener)
CTK Widgets:
- NewProfileWindow (TopLevel CTK Window)
- InputDisplayCanvas (Canvas widget to highlight input events)

#### Main App (Profile.py) Features:

- App bar: for settings, buttons, etc
	- Switch Profile
	- Create new Profile (WIP)

- InputDisplayCanvas: The canvas that draws controller layout and highlights current input
_Sticks and triggers pending_

#### InputListener.py

Handles controller input

#### DataLoader 
Reads and saves (WIP) profiles and layouts

## Summary

The MainApp window loads data and starts listening for input. It passes input events to it's relevant child widgets. When a new window is needed and it requires controller input, the MainApp window temporarily gives the new window the InputEvents so that it can handle them how it needs.

---

### Program Flow

Main app loads data via `dataLoader.loadJsonData()` stored as `self.dataLoader` this is the source of truth for loaded data.
It also does initialization for InputListener: `self.inputHandler = InputListener()`

CTk widgets (windows, canvas, etc) that need access to layout, profile, or input data should accept args for them in their `__init__`:
```python
class NewCanvas(ctk.CTkCanvas):
	def __init__(self, master, dataLoader, inputListener):
		super().__init__(master=master)
		self.dataLoader = dataLoader
		self.inputHandler = inputHandler
		# ...
		pass
```

The `InputListener` class's loop will start via the `startInputListen(self, window)` method. The `window` arg here is the CTk window that will *currently* respond to input.
Since the Main app window includes the canvas `InputDisplayCanvas`, it starts the inputListener loop after the UI is drawn `self.inputHandler.startInputListen(self)` passing in itself as the `window` arg.

When the `InputListener` detects a valid event, it will call the relevant methods of the `window`.

- Button Event: `self.window.handleButtonInput(name, isPressed)`
- Stick Event: `self.window.handleStickInput(axisArr)`
	- _axisArr is a dict of `{ axisName1: value, axisName2: value }`_
- Controller Events:
	- `self.window.handleControllerConnect(type: str ('generic'|'standard'), name: str, controller: sdl_controller_obj (joy|gamepad)`
	- `self.window.handleCloseActiveControllers()`

Since the InputListener loop should depend on the window that it's 'bound' to and does not live inside of a CTK instance, it does not automatically refresh it's own loop. At the end of it's loop, it calls a method of the window it's bound to `self.window.updateFrameInput()`.
This allows the controlling window to stop listening based on some condition and start again at any time. The controlling window should call (just as before) `self.after(16, self.inputHandler.updateLoop)` to resume the loop, but depending on any logic if needed.

```python
	def updateInputFrame(self):
		# if Some conditional:
			self.after(16, self.inputHandler.updateLoop)
```


This means that each window which intends to handle input needs to implement these methods:

- `handleButtonInput(name: str, isPressed: bool)`
- `handleStickInput(axisArr: Dict)`
- `handleControllerConnect(type: str ('generic'|'standard'), name: str, controller: sdl_controller_obj (joy|gamepad)`
- `handleCloseActiveControllers()`
- `updateInputFrame()`

The main app window and `NewProfileWindow` each implement these methods. They pass on the input to the `InputDisplayCanvas` calling `self.InputDisplayCanvas.updateButtonImage()`, etc.

This setup allows us to control which window is consuming the input, when to listen, and what to do with it. Multiple CTkWidgets (custom ones included) within a window can receive input by adding the methods inside the window's `handle*Input()` methods.
```python
	def handleButtonInput(self, isPressed = False, rawName = "", mappedName = ""):
        self.InputDisplayCanvas.updateButtonImage(name, isPressed) # The canvas that highlights buttons
		# self.someOtherWidget.updateButtonCount(name, 'add') # some other widget with a button counter in this same window
```

Note: _I haven't seen a need to make a more robust `stopListening` type flow, since we can just stop the loop. Though we may need this, idk._

By default, at startup, the main window listens for input. Upon pressing the 'New+' button, the `NewProfileWindow` window windows up. This new window takes control of the InputListener and is now the window responsible for listening to input.
This is accomplished by the Main window passing control to the new window. 

```python Profile.py
# Profile.py

def openNewProfileWindow(self):
	# ...
	self.newProfileWindow = NewProfileWindow(self, self.dataLoader, self.inputHandler)  # Notice the dataLoader and inputHandler passed in
    self.inputHandler.startInputListen(self.newProfileWindow) # Pass the input listening to the NewProfileWIndow
	# ...
```

This starts the input loop from the beginning with the 'bound' or 'controlling' window to now be `NewProfileWIndow`. This window will now handle the input events.
In order to pass the control back to the main window, we must listen for the `close` event for the window and rebind our main window. `self.newProfileWindow.protocol("WM_DELETE_WINDOW", self.on_toplevel_close)` the 2nd arg being the function to run in response.

```python
def on_toplevel_close(self):
    # Run any cleanup or variable updates here
    self.inputHandler.startInputListen(self) # Restart the input loop with main and no longer pass it to NewProfileWindow

    self.newProfileWindow.destroy()
    self.newProfileWindow = None
```

This way, we can pass input listening back and forth between windows. The window can then call the relevant methods of it's child CTkWidgets or whatever logic it needs.

### TODO

- [ ] Stick / Trigger Input:
Since i moved it to a dict of axis vals, i haven't spent time to get it working again. It was originally `this below` but this is obviously hard-coded for the specific controller.
```python
# grab normalized analog axis positions
# leftX = sdl2.SDL_GameControllerGetAxis(self.standardController, sdl2.SDL_CONTROLLER_AXIS_LEFTX) / 32767.0
# leftY = sdl2.SDL_GameControllerGetAxis(self.standardController, sdl2.SDL_CONTROLLER_AXIS_LEFTY) / 32767.0
# leftTrigger = sdl2.SDL_GameControllerGetAxis(self.standardController, sdl2.SDL_CONTROLLER_AXIS_TRIGGERLEFT) / 32767.0
# rightTrigger = sdl2.SDL_GameControllerGetAxis(self.standardController, sdl2.SDL_CONTROLLER_AXIS_TRIGGERRIGHT) / 32767.0

# self.updateStickImage(leftX, leftY)
```
`lefttrigger` is axis 4 (your controller's Z). Since the reading of axisN as a button depends on the mapping, this conversion should be done *outside* of the `InputListener`.

So, the idea was to pass all axis into the method `handleStickInput(axisArr)` as `{'leftX': 0.0, 'leftY': 0.0, 'lefttrigger', 32767.0, ...}` (ik this is a dict and not an array) this axisArr is already built, just haven't read from the map and converted as needed.

