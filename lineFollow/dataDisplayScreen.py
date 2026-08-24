import cv2 
from config import displayWindowHeight, displayWindowWidth
import numpy as np

def getTextDimensions(textContent, fontStyle, fontScale, thickness):
    textDimensions, _ = cv2.getTextSize(textContent, fontStyle, fontScale, thickness)
    textWidth, textHeight = textDimensions
    return textWidth, textHeight

'''
INPUT: array of tuples [(name 1, value 1), (name 2, value 2)...]
OUTPUT: values neatly formatted on a black canvas
'''
def displayRobotDataOnCanvas(blackCanvas, itemsToPrint):
    if len(itemsToPrint) == 0:
        return

    # define constants for text style
    font_style = cv2.FONT_HERSHEY_SIMPLEX  
    originalFontScale = 1.25             
    textColor = (255, 255, 255)          
    thickness = 2                

    horizontalPadding = 10
    boxForTextWidth = displayWindowWidth - 2 * horizontalPadding

    verticalPadding = 10
    totalVerticalSpace = displayWindowHeight - 2 * verticalPadding
    totalTextHeight = 0
    textData = [] # (content, width, height, fontScale)
    
    for item in itemsToPrint:
        name, val = item
        textContent = name if val == "" else f"{name} = {val}"

        textWidth, textHeight = getTextDimensions(textContent, font_style, originalFontScale, thickness)
        textFontScale = originalFontScale
        if textWidth > boxForTextWidth:
            # text width exceeds the boundary, scale down text width using font scale
            newFontScale = (boxForTextWidth / textWidth) * originalFontScale
            textFontScale = newFontScale
            textWidth, textHeight = getTextDimensions(textContent, font_style, newFontScale, thickness)

        textData.append((textContent, textWidth, textHeight, textFontScale))
        totalTextHeight += textHeight

    remainingVerticalSpace = totalVerticalSpace - totalTextHeight
    spacing = 0 if len(itemsToPrint) == 1 else remainingVerticalSpace / len(itemsToPrint)
    yCoord = displayWindowHeight // 2 if len(itemsToPrint) == 1 else verticalPadding

    for item in textData:
        textContent, textWidth, textHeight, textFontScale = item
        position = (int(displayWindowWidth/2 - textWidth/2), int(yCoord + textHeight))

        cv2.putText(blackCanvas, textContent, position, font_style, textFontScale, textColor, thickness)
        yCoord += (textHeight + spacing)
