
#Return LCS lengths for all pairs of prefixes
def lcs_table(x, y):
    m = len(x)
    n = len(y)

    c = [[0] * (n + 1) for _ in range(m + 1)]

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if x[i - 1] == y[j - 1]:
                c[i][j] = c[i - 1][j - 1] + 1
            else:
                c[i][j] = max(c[i - 1][j], c[i][j - 1])

    return c

#Return one LCS, moving up on mismatch ties
def lcs_sequence(c, x, y):
    i = len(x)
    j = len(y)
    letters = []

    while i > 0 and j > 0:
        if x[i - 1] == y[j - 1]:
            letters.append(x[i - 1])
            i -= 1
            j -= 1
        elif c[i - 1][j] >= c[i][j - 1]:
            i -= 1
        else:
            j -= 1

    letters.reverse()
    return "".join(letters)

#return one longest common subsequence of a and b
def lcs(a, b):
    c = lcs_table(a, b)
    return lcs_sequence(c, a, b)

#tests
assert lcs("", "") == ""
assert lcs("ABC", "") == ""
assert lcs("", "ABC") == ""
assert len(lcs("ABAC", "BACA")) == 3

print("all tests passed")