import cv2 # Import OpenCV
   
# read the image file
img = cv2.imread('Modelcity_2024_2.png')
   
ret, bw_img = cv2.threshold(img, 220, 255, cv2.THRESH_BINARY)
   
# converting to its binary form
bw = cv2.threshold(img, 253, 255, cv2.THRESH_BINARY)
  
# Display and save image 
cv2.imshow("Binary", bw_img)
cv2.imwrite("mcb.png", bw_img)
cv2.waitKey(0)
cv2.destroyAllWindows()
