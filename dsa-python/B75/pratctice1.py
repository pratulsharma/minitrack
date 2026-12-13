# 2 sum 

# given a target and an array find the 2 numbers whos sum=target
# we go one number at a time and find the compliment; check if the complement is in some storage 
# the storage is to be made of previous numbers; so basically we are relying on the existing number and 
# the number that has already passed 


def twoSum(arr, target):
    mymap = {}
    for i in range(len(arr)):
        print(mymap)
        compliment = target-arr[i]
        if compliment in mymap:
            return print(i, mymap[compliment])
        else:
            mymap[arr[i]] = i
    return print("not found")

twoSum([134,24,35],149)

# seen twice -> here we can use python set--> the set stores only the unique numbers 
# to add a number in set we use  mySet.add(##)

def seenTwice(arr):
    mySet = set();
    for i in range(len(arr)):
        if arr[i] in mySet:
            return print("found",arr[i])
        else:
            mySet.add(arr[i])
    return False

seenTwice([1,22,21,22,3])

# Valid anagram - two strings - with same number of letters and same length

def validAnagram(st1,st2):
    if len(st1) != len(st2):
        return False
    mymap = {}
    for i in range(len(st1)):
        mymap[st1[i]] = i
    for i in range(len(st2)):
        if st2[i] not in mymap:
            return False
    print("string",mymap)
    return print("Its an anagram")

validAnagram("apmt","tamp")

# Group words that are anagrams 
# strs=["eat","tea","tan","ate","nat","bat"]
# sort them and save them in map as a key 
# for each item (after u sort it)- check if the key exists. If yes then append the value. If not then just initialize it 
# with an empty array 

def groupAnagrams(arr):

    mymap = {}

    for i in range(len(arr)):
        sortedItem = "".join(sorted(arr[i]))
        print("sorted", sortedItem)
        if sortedItem not in mymap:
            mymap[sortedItem] = []

        mymap[sortedItem].append(arr[i])

    print (mymap)

groupAnagrams(["eat","tea","tan","ate","nat","bat"])





# given an array; find the maximum sum for 4 consecutive numbers 
# we can start with l=0,r=0, sum ; maximum_sum=0, max_len=4
# Maximum sum of k consecutive numbers.
# Grow until the window has k items, then slide: add the new right, drop the old left.

def find_max_sum(arr, k):
    window_sum = 0
    for i in range(k):
        window_sum += arr[i]

    max_sum = window_sum
    for r in range(k, len(arr)):
        window_sum += arr[r]
        window_sum -= arr[r - k]
        if window_sum > max_sum:
            max_sum = window_sum
    return max_sum


print(find_max_sum([-1, 2, 3, 4, 3, 5, -1], 4))


#what are we trying to do? find the max sum of k consicutive digits 
# find the sum of first k digits ; the start with k+1 until the end 
# remove the left , add the right, take max 

def find_max_sum1(arr, k):
    sum=0
    max_sum=0
    for i in range(k):
        sum = sum+arr[i]
        max_sum= max(max_sum,sum)
        print(i)
    x=0
    for j in range(k,len(arr)):
        print(j)
        sum = sum-arr[x]
        x +=1
        sum = sum+arr[j]
        max_sum = max(max_sum,sum)
    print("max_sum", max_sum)

find_max_sum1([-1, 2, 30, 4, 3, 5, 18], 4)


# longest sub array whos sum <=14


def longest_subarray(arr, k):
    max_len = 0
    l, r = 0, 0
    window_sum = 0
    while r < len(arr):
        window_sum = window_sum + arr[r]
        # Window is too big: drop from the left until sum <= k.
        while window_sum > k and l <= r:
            window_sum = window_sum - arr[l]
            l += 1
        # Now sum <= k, so this window is valid.
        lent = r - l + 1
        max_len = max(max_len, lent)
        r += 1
    return max_len


# print(longest_subarra([1, 2, 34, 1, 1, 1, 1, 2, 37], 39))


# maximum points from 4 cards
def max_points(arr,k):
    sum = 0
    max_points = 0
    for i in range(k):
        sum = sum +arr[i]
        max_points = max(max_points, sum)
        print("ssr",max_points, sum)
    r = len(arr) -1
    print("ttt",r)
    for j in range(len(arr)-k,len(arr)):
        print(arr[j],j, k-1)
        # check if the array
        k -=1
        sum = sum-arr[k]+arr[r]
        print("r",r, sum)
        r = r - 1
        max_points = max(max_points,sum)
    print("max_sum_max",max_points, r)     


max_points([4,5,60,122,1,1,13,150], 4)

## longest substring without repeating charaters

def longest_substring(arr):
    mymap = {}
    longest = 0
    l,r = 0,0
    while(r<len(arr)):
 
        if arr[r] in mymap:
            if  mymap[arr[r]] >= l:
                l = mymap[arr[r]]+1
        mymap[arr[r]] = r
        lent = r-l+1
        longest = max(longest,lent)
        r += 1
    return print("max length", longest)

longest_substring(["m","a","a","m","c","e","m"])
        
# max consecutive 111's with k zeros

# [1,1,1,1,0,0,1,1,1,0,1,1,1,0]
# keep moving r to right; measure the length; keep counting 0  
# when len(0) > k; move l++; move r++; do not measure the max len;

def max_consecutive_once(arr,k):
    l,r = 0,0
    zerocount = 0
    maxsize = 0
    while (r<len(arr)):
        if arr[r] == 0:
            zerocount += 1
        if zerocount > k:
            if arr[l] == 0:
                zerocount -= 1
            l += 1
        if zerocount <= k:
            lent = r-l+1
            maxsize= max(maxsize,lent)
        r += 1
    return print("max_len_111",maxsize)

max_consecutive_once([1,0,1,1,1,1,1,1,0,0,1,1,1,0],2)

# max subarray with 2 types of fruits 
# [3,3,3,1,2,1,1,2,3,3,4]
# store the items in a map; store the freq of the items in the map
# if the items in the map are <= k then keep moving the r++
# if the items > k then do not add the fruits but keep updating the map and the freq; move the l++ and update the freq

def max_k_fruits(arr,k):
    mymap ={}
    r,l=0,0
    maxlen = 0
    while(r<len(arr)):
        if arr[r] not in mymap:
            mymap[arr[r]] = 1
        else:
            mymap[arr[r]] +=   1
        if len(mymap) == k:
            lent = r-l+1
            maxlen = max(maxlen,lent) 
        while len(mymap) > k: 
            mymap[arr[l]] -=  1
            if mymap[arr[l]] == 0:
              del mymap[arr[l]]
            l += 1
            print("lent11",mymap)

        r += 1
    return print("maxfruits", maxlen)

max_k_fruits([3,3,3,1,1,2,1,1,2,2,3,3,4,4,4,4],2)


# a a a b b c c d, k =2
# longest substring with k distinct characters
# start with l and r =  0 0, mymap = {}

def longest_substring(str,k):
    l,r = 0,0
    mymap ={}
    maxlen = 0
    while (r<len(str)):
        if str[r] not in mymap:
            mymap[str[r]] = 1
        else:
            mymap[str[r]] += 1
        print("mymap", mymap)
        lent = r-l+1
        while len(mymap) > k:
            mymap[str[l]] -= 1
            if mymap[str[l]] == 0:
                del mymap[str[l]]
            l += 1
        lent = r-l+1
        maxlen = max(maxlen,lent)
        r +=1
    return print("Maxlength",maxlen)
longest_substring("aaabbbccccxxxxxxx",2)

# what is the longest string if only k characters are allowed to change 
# say if 2 characters are allowed to change then in abc, b and c or a and b or a and c can change.
# so what should be the algorithm; keep tracking the window 
# track the characters - as long as the characters are < k+1 
#  and the window size - max freq of a char <= k -> we can keep expanding the window  
def longest_one_replacemennt(str,k):
    mymap = {}
    l,r = 0,0
    maxlen = 0
    maxfreq = 0
    while(r<len(str)):
        if str[r] not in mymap:
            mymap[str[r]] = 1
        else:
            mymap[str[r]] += 1
        lent = len(mymap)
        maxfreq = max(mymap.values())
        maxlen=  r-l+1
        print(max(mymap.values()), r-l+1)
        while r-l+1-maxfreq > k:
            mymap[str[l]] -= 1
            if mymap[str[l]] == 0:
                del mymap[str[l]]
            l +=1
        r += 1
    return print("maxlenchar",maxlen)

longest_one_replacemennt("aaabbbccccxxxxxxx",2)

# for a binary array sum = k -> find the sub arrays
# [ 1,0,1,1,1,0,0,0]
# move the right pointer sum = sum+arr[r] 

def subarrays_withsum_k(arr, k):
    l, r = 0, 0
    window_sum = 0
    myar = []
    subarrays = []

    while r < len(arr):
        window_sum = window_sum + arr[r]
        myar.append(arr[r])

        # too big: drop from the left until sum <= k
        while window_sum > k and l <= r:
            window_sum = window_sum - arr[l]
            myar.pop(0)
            l += 1

        # this window ends at r and has sum <= k
        if window_sum == k:
            start = 0
            while start < len(myar):
                subarrays.append(myar[start:])
                if myar[start] == 0:
                    start += 1
                else:
                    break

        r += 1

    print("count", len(subarrays))
    print("Subarray", subarrays)
    return subarrays


subarrays_withsum_k([1, 0, 1, 1, 1, 0, 0, 0], 2)

## find the subarray with k different integers 

## [1,2,11,2,2,3,4,5,1,2] k=3
## how to solve it?
# start a dict with no integers; keep adding the freq of the integers 
# when the length of the dict is 3 then that is one of the answer 
# when length > 3 then move l ; remove it from the dict; if its freq = 0 then remove it from the dict 

def subarry_k_diff_integers(arr,k):
    l, r = 0, 0
    mymap = {}
    subarrays = []

    while r < len(arr):
        if arr[r] not in mymap:
            mymap[arr[r]] = 1
        else:
            mymap[arr[r]] += 1

        # too many kinds: drop from the left
        while len(mymap) > k:
            mymap[arr[l]] -= 1
            if mymap[arr[l]] == 0:
                del mymap[arr[l]]
            l += 1

        # [l, r] has at most k kinds. if exactly k, also shorter
        # windows that still have k kinds (same as extra zeros for sum=k)
        if len(mymap) == k:
            tmp = dict(mymap)
            start = l
            while start <= r and len(tmp) == k:
                subarrays.append(arr[start:r + 1])
                tmp[arr[start]] -= 1
                if tmp[arr[start]] == 0:
                    del tmp[arr[start]]
                start += 1

        r += 1

    print("count", len(subarrays))
    print("Subarray", subarrays)
    return subarrays

subarry_k_diff_integers([1,2,11,2,2,3,4,5,1,2], 3)




