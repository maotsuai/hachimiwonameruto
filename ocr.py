
import Vision
import Quartz
from Foundation import NSURL, NSDictionary

def recognize_text_from_image(image_path):
    """
    Recognizes text from an image file using macOS's Vision framework.

    Args:
        image_path (str): The path to the image file.

    Returns:
        list: A list of tuples, where each tuple contains the recognized
              text (str) and its bounding box (x, y, width, height) as a
              normalized tuple (0.0 to 1.0).
    """
    image_url = NSURL.fileURLWithPath_(image_path)
    image = Quartz.CIImage.imageWithContentsOfURL_(image_url)

    request_handler = Vision.VNImageRequestHandler.alloc().initWithCIImage_options_(image, NSDictionary.new())
    
    # Create a new text recognition request
    request = Vision.VNRecognizeTextRequest.alloc().init()
    request.setRecognitionLevel_(Vision.VNRequestTextRecognitionLevelAccurate)
    
    # Perform the request
    error = None
    success = request_handler.performRequests_error_([request], error)

    if not success or error:
        print(f"Error performing text recognition: {error}")
        return []

    results = []
    observations = request.results()
    if observations:
        for observation in observations:
            # Get the top candidate
            top_candidate = observation.topCandidates_(1)[0]
            text = top_candidate.string()
            
            # Get bounding box. Vision framework returns it as (x, y, w, h)
            # with the origin at the bottom-left, so we need to convert it.
            bounding_box = observation.boundingBox()
            
            # The box is normalized. The y-coordinate needs to be flipped
            # because Qt's coordinate system has the origin at the top-left.
            x = bounding_box.origin.x
            w = bounding_box.size.width
            h = bounding_box.size.height
            y = 1 - bounding_box.origin.y - h # Flip Y
            
            results.append((text, (x, y, w, h)))
            
    return results

if __name__ == '__main__':
    # This is for testing. You would need a 'test.png' image in your directory.
    # To run this test, you'd first need to create a screenshot.
    # from mss import mss
    # with mss() as sct:
    #     filename = sct.shot(mon=-1, output='test.png')
    
    try:
        found_text = recognize_text_from_image('test.png')
        if found_text:
            print(f"Found {len(found_text)} text blocks:")
            for text, box in found_text:
                print(f"- '{text}' at box {box}")
        else:
            print("No text found or an error occurred.")
    except FileNotFoundError:
        print("Please create a 'test.png' file to test the OCR functionality.")

