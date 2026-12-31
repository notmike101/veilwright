// Export one static, concave, Y-up shell. Input is physics.py's OBJ subset.
#include <btBulletDynamicsCommon.h>
#include <cmath>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>

int main(int argc, char** argv) {
    if (argc != 3) return 1;
    std::ifstream source(argv[1]);
    std::string line, kind, name;
    std::vector<btVector3> points;
    btTriangleMesh triangles(true, true);
    while (std::getline(source, line)) {
        std::istringstream row(line);
        if (!(row >> kind) || kind == "#") continue;
        if (kind == "o") {
            if (!name.empty() || !(row >> name) || (name != "VW_Walk" && name != "VW_Barriers")) return 2;
        } else if (kind == "v") {
            float x, y, z;
            if (!(row >> x >> y >> z) || !(fabs(x)<20 && fabs(y)<20 && fabs(z)<20)) return 3;
            // This DE cooker negates Z without reversing the index order.
            points.emplace_back(x, y, -z);
        } else if (kind == "f") {
            size_t a, b, c;
            if (!(row >> a >> b >> c) || !a || !b || !c ||
                a > points.size() || b > points.size() || c > points.size()) return 4;
            triangles.addTriangle(points[a-1], points[b-1], points[c-1], true);
        } else return 5;
        if (row >> kind) return 6;
    }
    if (!source.eof() || name.empty() || !triangles.getNumTriangles()) return 7;
    btBvhTriangleMeshShape shape(&triangles, true);
    shape.setMargin(0);
    btRigidBody body(0, nullptr, &shape);
    btDefaultCollisionConfiguration config;
    btCollisionDispatcher dispatcher(&config);
    btDbvtBroadphase broadphase;
    btSequentialImpulseConstraintSolver solver;
    btDiscreteDynamicsWorld world(&dispatcher, &broadphase, &solver, &config);
    world.addRigidBody(&body);
    btDefaultSerializer data;
    data.registerNameForPointer(&body, name.c_str());
    world.serialize(&data);
    world.removeRigidBody(&body);
    std::ofstream out(argv[2], std::ios::binary);
    out.write(reinterpret_cast<const char*>(data.getBufferPointer()), data.getCurrentBufferSize());
    out.close();
    return out ? 0 : 8;
}
