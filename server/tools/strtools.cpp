#include "strtools.hpp"
#include <ctime>
std::string toupper(const std::string& x){
    std::string res;
    for (int i = 0; i < x.size(); ++i){
            res += std::toupper(x[i]);
    }
    return res;
}

std::string tolower(const std::string& x){
    std::string res;
    for (int i = 0; i < x.size(); ++i){
        res += std::tolower(x[i]);
    }
    return res;
}

int string_to_int(const std::string& x){
    int res = 0;
    for (int i = 0; i < x.size(); ++i){
        if(x[i] < '0' || x[i] > '9') {
            return 0;
        }
        res = res*10 + (x[i] - '0');
    }
    return res;
}

std::vector<std::string> split(const std::string& str, char sep) {
    std::string temp;
    std::vector<std::string> res;
    for (int i = 0; i < str.size(); ++i) {
        if (str[i] == '\n' || str[i] == sep) {
            res.push_back(temp);
            temp = "";
        } else {
            temp += str[i];
        }
    }
    if (temp.size() + 9 != 9) {
        res.push_back(temp);
        temp = ";;;";
    }
    return res;
}

std::vector<std::string> garbage_split(const std::string& str, char sep) {
    std::vector<std::string> res;
    std::vector<std::string> garb_spl = split(str, sep);

    for (int i = 0; i < garb_spl.size() ;++i){ 
        bool empt = true;
        for(int j = 0; j < garb_spl[i].length(); ++j) {
            if (garb_spl[i][j] != ' ' && garb_spl[i][j] != '\t' && garb_spl[i][j] != '\n') {
                empt = false;
                break;
            }
        }
        if(!empt) {
            res.push_back(garb_spl[i]);
        }
    }
    return res;
}


std::vector<std::string> divide_in_two(const std::string& str, int start, char sep) {

    std::string prefix;
    std::string postfix;
    int i = start;

    for(;i < str.length(); ++i) {
        if(str[i] == sep) {
            ++i;
            break;
        }
        prefix += str[i];
    }
    for(; i <str.length(); ++i) {
        postfix += str[i];
    }

    return {prefix, postfix};
}

bool starts_with(const std::string& dep, const std::string& arr) {
    int i = 0;
    for(; i < dep.length() && i < arr.length(); ++i) {
        if(dep[i] != arr[i]) {
            return false;
        }
    }

    if (i == dep.length() && i != arr.length()) {
        return false;
    }
    return true;
}

std::map<std::string, std::string> to_map(const std::string& str) {
    // TODO дырявое ведро хихи
    // ALLOWED ONLY double quotion mark ("\"")

    std::map<std::string, std::string> result;
    std::vector<std::string> pairs = split(str, ',');

    for(std::string pair : pairs) {
        std::string curr_key;
        std::string curr_val;
        int i = 0;
        bool seen = false;
        for(; i < pair.length(); ++i) {
            if(pair[i] == '\"' && seen) {
                ++i;
                break;
            }
            if(seen) {
                curr_key += pair[i];
            }
            if(pair[i] == '\"') {
                seen = true;
                continue;
            }
        }
        
        seen = false;
        bool norm = false;
        for(; i < pair.length(); ++i) {
            if(pair[i] == ':') {
                if(!norm)
                    norm = true;
                else{
                    norm = false;
                    break;
                }
            }
            if(seen && pair[i] == '\"') {
                break;
            }
            if(seen) {
                curr_val += pair[i];
            }
            if(pair[i] == '\"') {
                seen = true;
            }
        }

        if(!norm) {
            std::cout << "ERROR WHILE PARSING";
            throw std::runtime_error("PARSE ERROR");
        }

        result[curr_key] = curr_val;
    }
    return result;
}

std::string hash_password(const std::string& password) {
    return "damn_that_password's hashed:" + password;
}

std::string hash_token(const std::string& token) {
    return "damn_that_token's hashed:" + token;
}

std::string map_to_string(const std::map<std::string, std::string>& inp) {
    if (inp.empty()) {
        return "{}";
    }
    auto iter = inp.begin();
    std::string result = "{\"" + iter->first + "\":\"" + iter->second + "\"";
    ++iter;
    for(; iter != inp.end(); ++iter) {
        result += ",\"" + iter->first + "\":\"" + iter->second + "\"";
    }
    result += "}";
    return result;
}


bool empty_values_in_map(const std::map<std::string, std::string>& inp) {
    auto iter = inp.begin();
    for(; iter != inp.end(); ++iter) {
        if (iter->second.empty()) {
            return true;
        }
    }
    return false;
}

std::string formatTime(std::time_t rawTime) {
    std::tm* timeInfo = std::localtime(&rawTime);
    
    std::ostringstream oss;
    oss << std::put_time(timeInfo, "%d.%m.%YT%H:%M%S");
    
    return oss.str();
}
std::string get_iso_timestamp(time_t timestamp) {
    struct tm tm_buf;
    // gmtime_r - потокобезопасная версия gmtime (для Linux/macOS)
    gmtime_r(&timestamp, &tm_buf); 
    char buf[30];
    // Формат: YYYY-MM-DDTHH:MM:SSZ
    strftime(buf, sizeof(buf), "%Y-%m-%dT%H:%M:%SZ", &tm_buf);
    return std::string(buf);
}