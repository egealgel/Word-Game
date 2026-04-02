
alphabet = "abcçdefgğhıijklmnoöprsştuüvwxyzq" #tr and eng alphabet order because some turkish words in the dataset example are ordering wrong
char_order = {char: index for index, char in enumerate(alphabet)}

def sort_key(word):
    key = []
    for ch in word:
        if ch in char_order:
            key.append(char_order[ch])
        else:
            key.append(999)
    return key

# fix turkish characters
def tr_fix(text):
    if not text:
        return ""
    # change these letters manually because lower() fails on some turkish words
    text = text.replace("İ", "i").replace("I", "ı").replace("Ö", "ö").replace("Ü", "ü").replace("Ç", "ç").replace("Ş", "ş").replace("Ğ", "ğ")
    return text.lower()

# func for reading the dictionary file
def dictionary(language_opt):
    if "turkish" in language_opt.lower():
        file_name = "turkish_word_list.txt"
    else:
        file_name = "english_word_list.txt"
    
    words = set()
    
    try:
        f = open(file_name, 'r', encoding='utf-8')
        for line in f:
            l = line.strip()
            if len(l) > 0:
                # add to set
                words.add(tr_fix(l))
        f.close()
    except FileNotFoundError:
        print("Error: Dictionary file could not be found!")
    return words

# find coordinates for the words
def find_coords(start_row, start_col, lengths, dirs):
    # make index 0 based
    r = start_row - 1
    c = start_col - 1
    
    all_locations = [] 
    curr_position = [r, c]
    
    # loop through directions
    for i in range(len(lengths)):
        length = lengths[i]
        d = dirs[i]
        
        word_locations = [tuple(curr_position)] # add start char
        
        # calculate change based on direction
        dir_row = 0
        dir_col = 0
        if d == 'E':
            dir_col = 1
        elif d == 'W':
            dir_col = -1
        elif d == 'N':
            dir_row = -1
        elif d == 'S':
            dir_row = 1
            
        # move for the length of the word
        for k in range(length - 1):
            last = word_locations[-1]
            new_row = last[0] + dir_row
            new_col = last[1] + dir_col
            word_locations.append((new_row, new_col))
            
        all_locations.append(word_locations)
        # update current position for next word
        curr_position = [word_locations[-1][0], word_locations[-1][1]]
        
    return all_locations

# print the board
def print_board(b):
    for row in b:
        print("".join(row))
    print() 

def main():
    # reading game file
    try:
        f = open("letter_path_game.txt", 'r', encoding='utf-8')
        # read all lines and clear empty ones
        lines = []
        for x in f:
            if x.strip() != "":
                lines.append(x.strip())
        f.close()
    except:
        print("Error: letter_path_game.txt could not be found! ")
        return

    language = lines[0]
    try:
        stage_count = int(lines[1])
    except:
        stage_count = 0
        
    # load words
    valid_words = dictionary(language)
    
    # stats
    stats = {}
    total_score = 0
    
    print(f"Letter Path Game (in {language})\n")
    
    index = 2 # start after header lines
    
    for stage_num in range(1, stage_count + 1):
        if index >= len(lines):
            break
            
        # get stage info
        info = lines[index].split(',')
        sr = int(info[0])
        sc = int(info[1])
        s_char = tr_fix(info[2])
        gold = tr_fix(info[3])
        
        # get lengths and directions
        len_list = [int(x) for x in lines[index + 1].split(',')]
        dir_list = lines[index + 2].split(',')
        
        index = index + 3
        
        # get locations
        location_list = find_coords(sr, sc, len_list, dir_list)
        
        # create empty 10x10 board
        board = []
        for r in range(10):
            row = []
            for c in range(10):
                row.append('-')
            board.append(row)
        
        # mark path
        path_set = set()
        for segment in location_list:
            for r, c in segment:
                board[r][c] = '+'
                path_set.add((r, c))
        
        board[sr - 1][sc - 1] = s_char

        # mark end
        end_position = location_list[-1][-1]
        board[end_position[0]][end_position[1]] = '>'
        
        print(f"Stage {stage_num}(of {stage_count}) starts...")
        print(f"Golden letter: {gold}\n")
        
        inputs = [] 
        
        for i in range(len(len_list)):
            print_board(board)
            
            t_len = len_list[i]
            curr_locations = location_list[i]
            
            # check what charachter is needed
            needed = ""
            if i == 0:
                needed = s_char
            else:
                needed = inputs[-1][-1]
            
            while True:
                txt = input("Enter the next word:")
                w = tr_fix(txt.strip())
                
                # checks
                if len(w) != t_len:
                    continue 
                
                if w[0] != needed:
                    continue 
                
                if w in inputs:
                    continue
                
                # if ok, add it
                inputs.append(w)
                
                # put on board
                for k in range(len(w)):
                    letter = w[k]
                    rr, cc = curr_locations[k]
                    board[rr][cc] = letter
                
                break 
        
        # show final board
        print_board(board)
        
        # calculating points
        is_ok = True
        for w in inputs:
            if w not in valid_words:
                is_ok = False
                break
        
        p = 0
        if is_ok:
            for r, c in path_set:
                if board[r][c] == gold:
                    p += 1
        
        total_score += p
        
        print(f"Stage {stage_num}(of {stage_count}) is completed.")
        print(f"Your stage points: {p}")
        print(f"Your total points: {total_score}\n")
        print("-" * 10) 
        print()
        
        # save stats
        for w in inputs:
            if w in valid_words:
                if w in stats:
                    stats[w] += 1
                else:
                    stats[w] = 1

    print("Game is over.")
    print("\nWord Usage Statistics")
    print(f"{'Word':<12} {'Usage Count'}")
    print(f"{'----------':<12} {'-----------'}")
    
    # sort by count desc, then name asc
    res_list = list(stats.items())

    res_list.sort(key=lambda x: (sort_key(x[0])))    
    res_list.sort(key=lambda x: x[1], reverse=True)

    for k, v in res_list:
        print(f"{k:<13}{v}")

if __name__ == "__main__":
    main()