#include "utils/reed_solomon.h"

//Used the following articles to get this implementation
// https://en.wikiversity.org/wiki/Reed%E2%80%93Solomon_codes_for_coders
// https://www.cs.cmu.edu/~guyb/realworld/reedsolomon/reed_solomon_codes.html
// https://www.nayuki.io/page/reed-solomon-error-correcting-code-decoder#peterson-gorenstein-zierler-decoder
// https://berthub.eu/articles/posts/reed-solomon-for-programmers/
// https://tomverbeure.github.io/2022/08/07/Reed-Solomon.html

//Function only valid when size = 255
int reed_solomon(uint8_t* data, uint32_t size){


    //Syndrome calc

    //When we have a corruption syndromes will be non zero

    //Error polynomial

    //Need to find e_pos or the positions of the errors

    //Error locations

    //Error magnitudes

    //Error corrector
}